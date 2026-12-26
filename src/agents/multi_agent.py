import json
import time
from typing import Any, Dict, List, TypedDict
from langgraph.graph import END, START, StateGraph
from src.config import (
    MAX_TOOL_CALLS,
    MULTI_AGENT_MAX_PLANNER_TURNS,
    MULTI_AGENT_MAX_VERIFIER_ROUNDS,
    ROUTER_RANGE,
)
from src.faults import FaultCase
from src.llm import chat_completion, load_topology_meta_str, parse_diagnosis_json, parse_json_object
from src.schemas import AgentRunResult
from src.tools import OPENAI_TOOLS, TOOL_MAP

PLANNER_PROMPT = """You are the **Planner** (Lead NetOps Architect) in a 3-agent RCA team (Planner, Investigator, Verifier).
Troubleshooting Strategy:
1. Use binary-search / path-isolation along the active path (H1->R1->R2->R4->R6->H2, or backup R1->R3->R5->R6 if primary is in maintenance).
   Scale note: R1-R6 are the two-AS core; additional routers up to __RANGE__ are OSPF-only aggregation/access sites attached to that core. If evidence points to one of them, investigate it and its neighbors too.
2. If the symptom mentions a link is in "scheduled maintenance", do NOT blame that maintenance link—find the OTHER fault breaking connectivity.
3. If routing tables and OSPF/BGP look healthy, instruct Investigator to check iptables ACLs using tool_show_running_config(node, section="acl").
4. Distinguish root cause from protocol symptoms: if a router interface has a wrong IP, duplicate IP, or admin shutdown causing BGP/OSPF to drop, classify it as Interface_IP_Error (not BGP_Error/OSPF_Error).
5. Interface DOWN disambiguation: if an interface is DOWN in `ip link` AND `shutdown` appears in FRR `show running-config`, classify as `Interface_IP_Error` (Admin_Shutdown). If an interface is DOWN in `ip link` WITHOUT `shutdown` in `running-config` (or has `tc netem` packet loss), classify as `Physical_Link`.

Valid fault_category values (EXACT): Physical_Link, OSPF_Error, BGP_Error, ACL_Error, Interface_IP_Error.

Decide NEXT action in strict JSON:
- If you need more CLI evidence:
  {"action": "INVESTIGATE", "task": "Specific instructions for Investigator: which nodes/tools to run and what to check."}
- If you have enough verified evidence to pinpoint the exact faulty router (__RANGE__) and category:
  {
    "action": "FINALIZE",
    "diagnosis": {
      "faulty_device": "single router name in __RANGE__, e.g. R2",
      "fault_category": "Physical_Link|OSPF_Error|BGP_Error|ACL_Error|Interface_IP_Error",
      "fault_subcategory": "short_name",
      "root_cause_explanation": "concise technical explanation",
      "evidence_commands": ["cmd1", "cmd2"],
      "recommended_fix": "concise fix"
    }
  }"""

FINAL_SYNTH_PROMPT = """You are a Network RCA synthesizer. Tools are DISABLED.
Based ONLY on the collected Investigator findings, output a single valid JSON object with EXACT keys:
{
  "faulty_device": "single router name in __RANGE__, e.g. R2",
  "fault_category": "Physical_Link|OSPF_Error|BGP_Error|ACL_Error|Interface_IP_Error",
  "fault_subcategory": "short_name",
  "root_cause_explanation": "concise technical explanation",
  "evidence_commands": ["cmd1"],
  "recommended_fix": "concise fix"
}
Use ONLY one of those 5 exact fault_category strings."""
PLANNER_PROMPT = PLANNER_PROMPT.replace("__RANGE__", ROUTER_RANGE)
FINAL_SYNTH_PROMPT = FINAL_SYNTH_PROMPT.replace("__RANGE__", ROUTER_RANGE)

INVESTIGATOR_PROMPT = """You are the **Investigator** (CLI Execution Specialist).
Execute the Planner's requested checks using ONLY the 7 declared read-only CLI tools (max 3-4 tool calls per round).
After running the tools, summarize ONLY the key technical facts, exact interface states, protocol states, ACL rules, or anomalies observed—strip out noise/boilerplate so the Planner's context stays clean and concise."""

VERIFIER_PROMPT = """You are the **Verifier** (Independent Auditor).
Review the Planner's proposed diagnosis against the collected Investigator evidence.
Check:
1. Does the CLI evidence actually prove the named router (__RANGE__) has the stated fault?
2. Did the Planner accidentally blame a link that the symptom explicitly said is in "scheduled maintenance"?
3. Is fault_category one of the 5 EXACT values: Physical_Link, OSPF_Error, BGP_Error, ACL_Error, Interface_IP_Error? (Remember: wrong IP / duplicate IP / FRR admin shutdown is Interface_IP_Error, not BGP_Error).

Respond ONLY in strict JSON:
{"verdict": "APPROVED", "reason": "brief confirmation"}
OR
{"verdict": "REJECTED", "reason": "specific missing evidence or contradiction that Planner must investigate next"}"""
VERIFIER_PROMPT = VERIFIER_PROMPT.replace("__RANGE__", ROUTER_RANGE)


class MultiAgentState(TypedDict):
    symptom: str
    topology: str
    findings: List[str]
    next_task: str
    proposed_diagnosis: Dict[str, Any]
    verifier_feedback: str
    verdict: str
    verifier_rounds: int
    planner_turns: int
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    tool_trace: List[Dict[str, Any]]
    dialogue_log: List[Dict[str, Any]]
    hit_cutoff: bool


def run_multi_agent(case: FaultCase, model_name: str) -> AgentRunResult:
    t0 = time.perf_counter()
    res = AgentRunResult(
        case_id=case.case_id,
        category=case.category,
        subcategory=case.subcategory,
        gt_device=case.faulty_device,
        system="multi_agent",
        model=model_name,
    )
    try:
        def planner_node(state: MultiAgentState) -> Dict[str, Any]:
            findings_txt = "\n\n".join(state["findings"]) if state["findings"] else "(None yet — start by isolating the path or checking H1 probes.)"
            fb_txt = f"\nVerifier Feedback (REJECTED): {state['verifier_feedback']}" if state["verifier_feedback"] else ""
            budget_left = MAX_TOOL_CALLS - len(state["tool_trace"])
            prompt = (
                f"Incident Symptom: {state['symptom']}\n\n"
                f"Topology Metadata:\n{state['topology']}\n\n"
                f"Investigator Findings:\n{findings_txt}{fb_txt}\n\n"
                f"Planner Turn: {state['planner_turns'] + 1}/{MULTI_AGENT_MAX_PLANNER_TURNS} | Remaining Tool Budget: {budget_left}. Output strict JSON."
            )
            content, _, pt, ct, tt = chat_completion(
                model_name,
                [{"role": "system", "content": PLANNER_PROMPT}, {"role": "user", "content": prompt}],
            )
            parsed = parse_json_object(content)
            dlog = list(state["dialogue_log"])

            diag = parsed.get("diagnosis")
            if (
                parsed.get("action") == "FINALIZE"
                and isinstance(diag, dict)
                and diag.get("faulty_device")
                and diag.get("fault_category")
            ):
                dlog.append({"role": "Planner", "turn": state["planner_turns"] + 1, "action": "FINALIZE", "content": diag})
                return {
                    "proposed_diagnosis": diag,
                    "next_task": "",
                    "planner_turns": state["planner_turns"] + 1,
                    "prompt_tokens": state["prompt_tokens"] + pt,
                    "completion_tokens": state["completion_tokens"] + ct,
                    "total_tokens": state["total_tokens"] + tt,
                    "dialogue_log": dlog,
                }

            if budget_left <= 0 or state["planner_turns"] + 1 >= MULTI_AGENT_MAX_PLANNER_TURNS:
                synth_prompt = (
                    f"Incident Symptom: {state['symptom']}\n\nCollected Findings:\n{findings_txt}\n\n"
                    "Tool/turn budget exhausted. Output ONLY valid JSON diagnosis now."
                )
                sc, _, spt, sct, stt = chat_completion(
                    model_name,
                    [{"role": "system", "content": FINAL_SYNTH_PROMPT}, {"role": "user", "content": synth_prompt}],
                )
                diag = parse_diagnosis_json(sc)
                dlog.append({"role": "Planner", "turn": state["planner_turns"] + 1, "action": "FORCE_FINAL", "content": diag or sc[:300]})
                return {
                    "proposed_diagnosis": diag,
                    "next_task": "",
                    "planner_turns": state["planner_turns"] + 1,
                    "prompt_tokens": state["prompt_tokens"] + pt + spt,
                    "completion_tokens": state["completion_tokens"] + ct + sct,
                    "total_tokens": state["total_tokens"] + tt + stt,
                    "dialogue_log": dlog,
                    "hit_cutoff": True,
                }

            task = parsed.get("task") or "Run traceroute from H1 to 10.2.2.20 and ping 10.2.2.20 to isolate the failing hop."
            dlog.append({"role": "Planner", "turn": state["planner_turns"] + 1, "action": "INVESTIGATE", "content": task})
            return {
                "next_task": task,
                "planner_turns": state["planner_turns"] + 1,
                "prompt_tokens": state["prompt_tokens"] + pt,
                "completion_tokens": state["completion_tokens"] + ct,
                "total_tokens": state["total_tokens"] + tt,
                "dialogue_log": dlog,
            }

        def investigator_node(state: MultiAgentState) -> Dict[str, Any]:
            msgs: List[Dict[str, Any]] = [
                {"role": "system", "content": INVESTIGATOR_PROMPT},
                {"role": "user", "content": f"Planner Task: {state['next_task']}"},
            ]
            pt_sum, ct_sum, tt_sum = 0, 0, 0
            new_traces = list(state["tool_trace"])
            round_idx = len(state["findings"]) + 1
            summary = ""

            for _ in range(4):
                if len(new_traces) >= MAX_TOOL_CALLS:
                    break
                content, tool_calls, pt, ct, tt = chat_completion(model_name, msgs, tools=OPENAI_TOOLS)
                pt_sum += pt
                ct_sum += ct
                tt_sum += tt
                assistant_msg: Dict[str, Any] = {"role": "assistant", "content": content or "Running CLI tools."}
                if tool_calls:
                    assistant_msg["tool_calls"] = [
                        {
                            "id": tc["id"],
                            "type": "function",
                            "function": {"name": tc["name"], "arguments": json.dumps(tc["args"])},
                        }
                        for tc in tool_calls
                    ]
                msgs.append(assistant_msg)
                if not tool_calls:
                    summary = content
                    break
                for tc in tool_calls:
                    if len(new_traces) >= MAX_TOOL_CALLS:
                        msgs.append({"role": "tool", "tool_call_id": tc["id"], "content": "[Shared tool budget exhausted]"})
                        continue
                    fn = TOOL_MAP.get(tc["name"])
                    if fn:
                        try:
                            out = fn(**tc["args"])
                        except Exception as e:
                            out = f"[Tool execution error: {e}]"
                    else:
                        out = f"[Unknown tool: {tc['name']}]"
                    msgs.append({"role": "tool", "tool_call_id": tc["id"], "content": out})
                    new_traces.append({
                        "step": round_idx,
                        "tool": tc["name"],
                        "args": tc["args"],
                        "output_preview": out[:300],
                    })

            if not summary:
                msgs.append({"role": "user", "content": "Summarize the exact technical findings concisely for the Planner."})
                summary, _, pt, ct, tt = chat_completion(model_name, msgs)
                pt_sum += pt
                ct_sum += ct
                tt_sum += tt

            dlog = list(state["dialogue_log"]) + [{"role": "Investigator", "round": round_idx, "content": summary}]
            return {
                "findings": state["findings"] + [f"[Round {round_idx}] Task: {state['next_task']}\nFindings: {summary}"],
                "tool_trace": new_traces,
                "dialogue_log": dlog,
                "prompt_tokens": state["prompt_tokens"] + pt_sum,
                "completion_tokens": state["completion_tokens"] + ct_sum,
                "total_tokens": state["total_tokens"] + tt_sum,
            }

        def verifier_node(state: MultiAgentState) -> Dict[str, Any]:
            findings_txt = "\n\n".join(state["findings"]) or "(No CLI evidence collected!)"
            prompt = (
                f"Incident Symptom: {state['symptom']}\n\n"
                f"Collected Evidence:\n{findings_txt}\n\n"
                f"Proposed Diagnosis:\n{json.dumps(state['proposed_diagnosis'], ensure_ascii=False, indent=2)}"
            )
            content, _, pt, ct, tt = chat_completion(
                model_name,
                [{"role": "system", "content": VERIFIER_PROMPT}, {"role": "user", "content": prompt}],
            )
            parsed = parse_json_object(content, required_keys=("verdict",))
            raw_verdict = str(parsed.get("verdict", "")).upper()
            is_approved = raw_verdict == "APPROVED"
            reason = str(parsed.get("reason", "Invalid verifier JSON or insufficient evidence."))
            new_rounds = state["verifier_rounds"] + 1
            hit_cutoff = state["hit_cutoff"] or (not is_approved and new_rounds >= MULTI_AGENT_MAX_VERIFIER_ROUNDS)
            dlog = list(state["dialogue_log"]) + [
                {"role": "Verifier", "round": new_rounds, "verdict": "APPROVED" if is_approved else "REJECTED", "reason": reason}
            ]
            return {
                "verdict": "APPROVED" if is_approved else "REJECTED",
                "verifier_feedback": "" if is_approved else reason,
                "verifier_rounds": new_rounds,
                "hit_cutoff": hit_cutoff,
                "dialogue_log": dlog,
                "prompt_tokens": state["prompt_tokens"] + pt,
                "completion_tokens": state["completion_tokens"] + ct,
                "total_tokens": state["total_tokens"] + tt,
            }

        def route_after_planner(state: MultiAgentState) -> str:
            if state["hit_cutoff"]:
                return END
            return "investigator" if state["next_task"] else "verifier"

        def route_after_verifier(state: MultiAgentState) -> str:
            if state["verdict"] == "APPROVED" or state["verifier_rounds"] >= MULTI_AGENT_MAX_VERIFIER_ROUNDS or state["hit_cutoff"]:
                return END
            return "planner"

        graph = StateGraph(MultiAgentState)
        graph.add_node("planner", planner_node)
        graph.add_node("investigator", investigator_node)
        graph.add_node("verifier", verifier_node)
        graph.add_edge(START, "planner")
        graph.add_conditional_edges("planner", route_after_planner, {"investigator": "investigator", "verifier": "verifier", END: END})
        graph.add_edge("investigator", "planner")
        graph.add_conditional_edges("verifier", route_after_verifier, {END: END, "planner": "planner"})
        app = graph.compile()

        init_state: MultiAgentState = {
            "symptom": case.symptom,
            "topology": load_topology_meta_str(),
            "findings": [],
            "next_task": "",
            "proposed_diagnosis": {},
            "verifier_feedback": "",
            "verdict": "",
            "verifier_rounds": 0,
            "planner_turns": 0,
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
            "tool_trace": [],
            "dialogue_log": [],
            "hit_cutoff": False,
        }
        final_state = app.invoke(init_state, config={"recursion_limit": 35})

        res.prompt_tokens = final_state["prompt_tokens"]
        res.completion_tokens = final_state["completion_tokens"]
        res.total_tokens = final_state["total_tokens"]
        res.tool_trace = final_state["tool_trace"]
        res.tool_calls_count = len(res.tool_trace)
        res.dialogue_log = final_state["dialogue_log"]
        res.verifier_rounds = final_state["verifier_rounds"]
        res.hit_cutoff = final_state["hit_cutoff"]
        res.prediction = final_state["proposed_diagnosis"]
        res.raw_output = json.dumps(final_state["proposed_diagnosis"], ensure_ascii=False)
    except Exception as e:
        res.error = str(e)
    res.latency_s = round(time.perf_counter() - t0, 3)
    return res
