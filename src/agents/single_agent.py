import json
import time
from typing import Any, Dict, List, TypedDict
from langgraph.graph import END, START, StateGraph
from src.config import MAX_TOOL_CALLS, ROUTER_RANGE
from src.faults import FaultCase
from src.llm import chat_completion, load_topology_meta_str, parse_diagnosis_json
from src.schemas import AgentRunResult
from src.tools import OPENAI_TOOLS, TOOL_MAP

SYSTEM_PROMPT = """You are an autonomous Network Troubleshooting Agent (ReAct).
Given an incident symptom and topology metadata, use ONLY the 7 declared read-only CLI tools (tool_ping, tool_traceroute, tool_show_ip_route, tool_show_ip_ospf_neighbor, tool_show_ip_bgp_summary, tool_show_running_config, tool_check_interface_status) to isolate and identify the SINGLE faulty router (__RANGE__) and root cause. Do NOT invent non-existent tools like tool_ssh.
Scale note: R1-R6 are the two-AS core; additional routers up to __RANGE__ are OSPF-only aggregation/access sites attached to that core. If evidence points to one of them, inspect it and its neighbors too.

Troubleshooting Strategy:
1. Use binary-search / path-isolation along the active path (H1->R1->R2->R4->R6->H2, or backup R1->R3->R5->R6 if primary is in maintenance).
2. If the symptom mentions a link is in "scheduled maintenance", do NOT blame that maintenance link—find the OTHER fault breaking connectivity.
3. If routing tables and OSPF/BGP look healthy, check iptables ACLs using tool_show_running_config(node, section="acl").
4. Distinguish root cause from protocol symptoms: if a router interface has a wrong IP, duplicate IP, or admin shutdown causing BGP/OSPF to drop, classify it as Interface_IP_Error (not BGP_Error/OSPF_Error).
5. Interface DOWN disambiguation: if an interface is DOWN in `ip link` AND `shutdown` appears in FRR `show running-config`, classify as `Interface_IP_Error` (Admin_Shutdown). If an interface is DOWN in `ip link` WITHOUT `shutdown` in `running-config` (or has `tc netem` packet loss), classify as `Physical_Link`.

Valid fault_category values (EXACT):
- Physical_Link (link down, packet loss via tc netem)
- OSPF_Error (missing network, passive-interface, MTU mismatch, wrong area, timer mismatch, missing redistribute bgp)
- BGP_Error (wrong remote-as, neighbor shutdown, TCP 179 blocked, missing advertisement, wrong neighbor IP)
- ACL_Error (iptables FORWARD drop ICMP/HTTP/host/subnet)
- Interface_IP_Error (wrong IP, duplicate IP, wrong subnet mask, admin shutdown in FRR)

When you have verified the root cause with CLI evidence, respond ONLY with valid JSON:
{
  "faulty_device": "single router name in __RANGE__, e.g. R2",
  "fault_category": "Physical_Link|OSPF_Error|BGP_Error|ACL_Error|Interface_IP_Error",
  "fault_subcategory": "short_name",
  "root_cause_explanation": "concise technical explanation",
  "evidence_commands": ["cmd1", "cmd2"],
  "recommended_fix": "concise fix"
}"""

FINAL_SYSTEM_PROMPT = """You are a Network RCA synthesizer. Tools are DISABLED—do NOT call or mention any tool syntax.
Based ONLY on the collected CLI evidence, output a single valid JSON object with EXACT keys:
{
  "faulty_device": "single router name in __RANGE__, e.g. R2",
  "fault_category": "Physical_Link|OSPF_Error|BGP_Error|ACL_Error|Interface_IP_Error",
  "fault_subcategory": "short_name",
  "root_cause_explanation": "concise technical explanation",
  "evidence_commands": ["cmd1"],
  "recommended_fix": "concise fix"
}
Use ONLY one of those 5 exact fault_category strings."""
SYSTEM_PROMPT = SYSTEM_PROMPT.replace("__RANGE__", ROUTER_RANGE)
FINAL_SYSTEM_PROMPT = FINAL_SYSTEM_PROMPT.replace("__RANGE__", ROUTER_RANGE)


class SingleAgentState(TypedDict):
    messages: List[Dict[str, Any]]
    pending_tool_calls: List[Dict[str, Any]]
    steps: int
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    tool_trace: List[Dict[str, Any]]
    final_content: str
    hit_cutoff: bool


def run_single_agent(case: FaultCase, model_name: str) -> AgentRunResult:
    t0 = time.perf_counter()
    res = AgentRunResult(
        case_id=case.case_id,
        category=case.category,
        subcategory=case.subcategory,
        gt_device=case.faulty_device,
        system="single_agent",
        model=model_name,
    )
    try:
        def agent_node(state: SingleAgentState) -> Dict[str, Any]:
            content, tool_calls, pt, ct, tt = chat_completion(
                model_name, state["messages"], tools=OPENAI_TOOLS
            )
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
            return {
                "messages": state["messages"] + [assistant_msg],
                "pending_tool_calls": tool_calls,
                "steps": state["steps"] + 1,
                "prompt_tokens": state["prompt_tokens"] + pt,
                "completion_tokens": state["completion_tokens"] + ct,
                "total_tokens": state["total_tokens"] + tt,
                "final_content": content,
            }

        def tools_node(state: SingleAgentState) -> Dict[str, Any]:
            new_msgs = list(state["messages"])
            new_trace = list(state["tool_trace"])
            for tc in state["pending_tool_calls"]:
                if len(new_trace) >= MAX_TOOL_CALLS:
                    new_msgs.append({"role": "tool", "tool_call_id": tc["id"], "content": "[Tool budget exhausted]"})
                    continue
                fn = TOOL_MAP.get(tc["name"])
                if fn:
                    try:
                        out = fn(**tc["args"])
                    except Exception as e:
                        out = f"[Tool execution error: {e}]"
                else:
                    out = f"[Unknown tool: {tc['name']}]"
                new_msgs.append({"role": "tool", "tool_call_id": tc["id"], "content": out})
                new_trace.append({
                    "step": state["steps"],
                    "tool": tc["name"],
                    "args": tc["args"],
                    "output_preview": out[:300],
                })
            return {"messages": new_msgs, "pending_tool_calls": [], "tool_trace": new_trace}

        def force_final_node(state: SingleAgentState) -> Dict[str, Any]:
            trace_summary = "\n".join(
                f"- Step {t['step']} {t['tool']}({t['args']}): {t['output_preview']}"
                for t in state["tool_trace"]
            ) or "(No tool outputs)"
            msgs = [
                {"role": "system", "content": FINAL_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": (
                        f"Incident Symptom: {case.symptom}\n\n"
                        f"Collected CLI Evidence:\n{trace_summary}\n\n"
                        "Output your final diagnosis NOW as a raw JSON object only."
                    ),
                },
            ]
            content, _, pt, ct, tt = chat_completion(model_name, msgs)
            if not parse_diagnosis_json(content):
                msgs.append({"role": "assistant", "content": content or "{}"})
                msgs.append({"role": "user", "content": 'Invalid format. Output ONLY raw JSON: {"faulty_device": "R1", "fault_category": "Physical_Link", "fault_subcategory": "...", "root_cause_explanation": "...", "evidence_commands": [], "recommended_fix": "..."}'})
                c2, _, pt2, ct2, tt2 = chat_completion(model_name, msgs)
                pt += pt2; ct += ct2; tt += tt2
                if parse_diagnosis_json(c2):
                    content = c2
            return {
                "final_content": content,
                "hit_cutoff": state["hit_cutoff"] or (len(state["tool_trace"]) >= MAX_TOOL_CALLS),
                "prompt_tokens": state["prompt_tokens"] + pt,
                "completion_tokens": state["completion_tokens"] + ct,
                "total_tokens": state["total_tokens"] + tt,
            }

        def should_continue(state: SingleAgentState) -> str:
            if state["pending_tool_calls"]:
                if len(state["tool_trace"]) >= MAX_TOOL_CALLS or state["steps"] >= MAX_TOOL_CALLS:
                    return "force_final"
                return "tools"
            if parse_diagnosis_json(state["final_content"]):
                return END
            return "force_final"

        graph = StateGraph(SingleAgentState)
        graph.add_node("agent", agent_node)
        graph.add_node("tools", tools_node)
        graph.add_node("force_final", force_final_node)
        graph.add_edge(START, "agent")
        graph.add_conditional_edges("agent", should_continue, {"tools": "tools", "force_final": "force_final", END: END})
        graph.add_edge("tools", "agent")
        graph.add_edge("force_final", END)
        app = graph.compile()

        topo = load_topology_meta_str()
        init_state: SingleAgentState = {
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"Incident Symptom: {case.symptom}\n\nTopology Metadata:\n{topo}"},
            ],
            "pending_tool_calls": [],
            "steps": 0,
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "total_tokens": 0,
            "tool_trace": [],
            "final_content": "",
            "hit_cutoff": False,
        }
        final_state = app.invoke(init_state, config={"recursion_limit": 35})

        res.prompt_tokens = final_state["prompt_tokens"]
        res.completion_tokens = final_state["completion_tokens"]
        res.total_tokens = final_state["total_tokens"]
        res.hit_cutoff = final_state["hit_cutoff"]
        res.tool_trace = final_state["tool_trace"]
        res.tool_calls_count = len(res.tool_trace)
        res.raw_output = final_state["final_content"]
        res.prediction = parse_diagnosis_json(res.raw_output)
    except Exception as e:
        res.error = str(e)
    res.latency_s = round(time.perf_counter() - t0, 3)
    return res
