"""Hierarchical Diagnostic Relay (V4).

Work is handed through three bounded, purpose-built roles:

1. Field Surveyor gathers broad raw evidence and a ``working_thesis``.
2. Mechanism Analyst inherits the raw ledger, re-interprets the mechanism and
   can spend additional probes to correct the first-line hypothesis.
3. Red-Team Reviewer inherits both raw ledger and proposal, actively tries to
   falsify it, and may spend a small final probe allowance before upholding or
   revising the diagnosis.

The pipeline has fixed stage budgets and no iterative return channel from the
Reviewer to the Surveyor (unlike V2's planner/verifier retry loop).  It is a
hierarchical handoff architecture: the upstream role owns evidence collection,
the midstream role owns mechanism classification, and the downstream role has
final revision authority.
"""

from __future__ import annotations

import json
import time
from typing import Any, Callable, Dict, List, Mapping, Optional, Sequence, Tuple

from src.agents.evidence import EvidenceLedger, normalize_evidence_ids
from src.agents.multi_agent_v2 import _normalize_diagnosis
from src.agents.team_common import (
    RCA_RUBRIC,
    VALID_FAULT_CATEGORIES,
    add_usage,
    run_react_worker,
    select_tool_schemas,
)
from src.config import MAX_TOOL_CALLS, ROUTER_RANGE, VALID_ROUTERS
from src.faults import FaultCase
from src.llm import chat_completion, load_topology_meta_str, parse_json_object
from src.schemas import AgentRunResult
from src.tools import OPENAI_TOOLS, TOOL_MAP

ChatFn = Callable[..., Tuple[str, List[Dict[str, Any]], int, int, int]]
ARCHITECTURE_VERSION = "multi_agent_v4_relay"
DEFAULT_STAGE_BUDGETS = (5, 5, 2)

SURVEYOR_RELAY_PROMPT = """You are the **Field Surveyor**, stage 1 of 3 in a hierarchical
diagnostic relay. You are on scene first: gather high-value raw read-only evidence and
form a working thesis, knowing that a Mechanism Analyst and a Red-Team Reviewer will
inherit your evidence and may correct you. Your prose is navigation; raw tool outputs
are the authoritative handoff.

Use your stage laboratory allowance to look at the observed symptom, likely path/edges,
and the most informative core devices. Do not spend calls on redundant probes. Compare
live state/configuration with the intended topology baseline. The working_thesis must
already be a complete diagnosis with at least one real evidence ID from your own calls,
but lower confidence is acceptable when classification is uncertain.
When a host has lost reachability, include the live interface link/admin/address state
of its first-hop router in the survey; routing tables alone do not show whether the
ingress link is down or its address is wrong.

__RUBRIC__

Return ONLY this strict JSON object at the end:
{
  "survey_summary": "concise account of the path, observations and strongest anomalies",
  "suspects": [{"device":"router", "layer":"what layer/mechanism", "why":"raw-evidence reason"}],
  "ruled_out": ["important alternatives that the evidence contradicts"],
  "working_thesis": {
    "faulty_device": "single active router name in __RANGE__",
    "fault_category": "Physical_Link|OSPF_Error|BGP_Error|ACL_Error|Interface_IP_Error",
    "fault_subcategory": "short_name",
    "root_cause_explanation": "concise mechanism",
    "evidence_commands": ["concrete CLI command(s)"],
    "recommended_fix": "concise fix",
    "evidence_ids": ["E1"]
  }
}
Never invent a tool result or an evidence ID.""".replace("__RUBRIC__", RCA_RUBRIC).replace(
    "__RANGE__", ROUTER_RANGE
)

ANALYST_RELAY_PROMPT = """You are the **Mechanism Analyst**, stage 2 of 3 in a hierarchical
diagnostic relay. You inherit all raw evidence and the Field Surveyor's report. The
Surveyor's narrative and working thesis are opinions, not facts; raw tool outputs are
authoritative. You own exact mechanism classification, so scrutinise the handoff:
an observed protocol failure may be downstream of an interface/IP/link root; a blocked
port 179 is a BGP fault; scheduled maintenance is excluded; the faulty device must host
the root anomaly, not merely show the symptom.

You may spend up to your additional stage allowance on targeted read-only tools that
resolve uncertainty or test a competing explanation. Do not repeat a probe already in
the ledger unless the new observation would settle a specific question. Afterwards
issue a complete final-proposal diagnosis, citing real global [E#] IDs from the shared
ledger. Every citation must exist; do not cite the Surveyor's prose as evidence.
Before deciding, explicitly compare observed interface addresses and live link/admin
state with the intended topology baseline. Running-config alone does not show an
operational link-layer failure: before excluding Physical_Link or Interface_IP_Error
for a suspected interface, obtain its live interface status if that record is not
already in the ledger. Follow any protocol alarm one step upstream: an
established/healthy downstream neighbor does not clear the router that actually
dropped the session or lost the route. Check both endpoints of an eBGP boundary when
the session does not establish; local ACLs alone do not prove the remote peer's policy.

__RUBRIC__

Return ONLY the strict diagnosis JSON object (no wrapper):
{
  "faulty_device": "single active router name in __RANGE__",
  "fault_category": "Physical_Link|OSPF_Error|BGP_Error|ACL_Error|Interface_IP_Error",
  "fault_subcategory": "short_name",
  "root_cause_explanation": "mechanism grounded in raw evidence, explicitly addressing alternatives",
  "evidence_commands": ["concrete CLI command(s)"],
  "recommended_fix": "concise fix",
  "evidence_ids": ["E1", "E2"]
}""".replace("__RUBRIC__", RCA_RUBRIC).replace("__RANGE__", ROUTER_RANGE)

REDTEAM_RELAY_PROMPT = """You are the **Red-Team Reviewer**, stage 3 of 3 in a hierarchical
diagnostic relay. You are independent of the Surveyor and Mechanism Analyst. Your job
is to try to falsify the proposed diagnosis, not to defend or rubber-stamp it.

Audit:
- Does raw evidence prove this exact device hosts the root cause, or only a downstream
  symptom? Could an earlier link/interface/IP/control-plane fault explain it?
- Is the exact category mechanism correct? Test Physical_Link versus Interface_IP_Error
  (FRR shutdown/wrong/duplicated IP versus link down/netem loss), OSPF/BGP configuration
  errors versus downstream alarms, and ACL policy drops versus TCP-179 BGP blocking.
- Was an explicitly scheduled-maintenance link wrongly blamed?
- Are cited records relevant, contradictory, unknown or merely summaries?

You may use up to your final-stage read-only laboratory allowance for fresh checks that
could actually change the decision. Do not spend calls restating known evidence. If the
existing raw evidence is insufficient after checks, say INCONCLUSIVE. Uphold only when
the raw records establish the claim. You have authority to REVISE the device/category.

Audit discipline:
- Before UPHOLD or REVISE, verify that each factual premise in the proposal cites a
  raw record from the correct router and layer. Never describe an unobserved router's
  ACL, interface, or protocol state as "clear" or "ACCEPT".
- If an unanswered question can be settled by a read-only tool and fresh budget
  remains, run that check before concluding. An unresolved central contradiction is
  not a reason to UPHOLD the proposal.
- For an eBGP session not established, inspect both endpoint routers' relevant
  evidence, including the remote endpoint's iptables when local policy is ACCEPT.
- For a suspected interface/IP fault, compare the live address and link/admin state
  against the intended topology; check the actual adjacent interface rather than a
  different interface on the same router.
- REVISE only when raw evidence positively establishes the replacement device and
  category. If the proposal looks doubtful but the evidence does not establish a
  specific alternative category, return INCONCLUSIVE instead of a speculative
  revision. A link-layer DOWN without an explicit FRR `shutdown` is Physical_Link,
  not Interface_IP_Error; an explicitly configured FRR `shutdown` is the reverse.

__RUBRIC__

Return ONLY strict JSON:
{
  "decision": "UPHOLD|REVISE|INCONCLUSIVE",
  "reason": "what your audit and any fresh checks established",
  "challenges": ["specific alternative or contradiction considered and its resolution"],
  "final_diagnosis": {
    "faulty_device": "single active router name in __RANGE__",
    "fault_category": "Physical_Link|OSPF_Error|BGP_Error|ACL_Error|Interface_IP_Error",
    "fault_subcategory": "short_name",
    "root_cause_explanation": "audited technical explanation",
    "evidence_commands": ["concrete CLI command(s)"],
    "recommended_fix": "concise fix",
    "evidence_ids": ["E1", "E2"]
  }
}
For UPHOLD, final_diagnosis restates the audited diagnosis (it may improve wording or
citations but keeps the same device/category). For REVISE it contains the corrected
diagnosis. For INCONCLUSIVE omit final_diagnosis or leave it empty. Cite only real
global [E#] IDs visible in the shared ledger."""
REDTEAM_RELAY_PROMPT = REDTEAM_RELAY_PROMPT.replace("__RUBRIC__", RCA_RUBRIC).replace(
    "__RANGE__", ROUTER_RANGE
)


def _stage_budgets(raw: Optional[Sequence[int]], max_tool_calls: int) -> List[int]:
    vals = [max(0, int(x)) for x in (raw or DEFAULT_STAGE_BUDGETS)]
    if len(vals) != 3:
        vals = list(DEFAULT_STAGE_BUDGETS)
    remaining = max(0, int(max_tool_calls))
    capped: List[int] = []
    for value in vals:
        take = min(value, remaining)
        capped.append(take)
        remaining -= take
    return capped


def run_multi_agent_relay(
    case: FaultCase,
    model_name: str,
    *,
    chat_fn: Optional[ChatFn] = None,
    tool_map: Optional[Mapping[str, Callable[..., str]]] = None,
    tool_schemas: Optional[Sequence[Dict[str, Any]]] = None,
    max_tool_calls: int = MAX_TOOL_CALLS,
    stage_budgets: Optional[Sequence[int]] = None,
    max_stage_steps: int = 8,
    repair_analyst: bool = True,
) -> AgentRunResult:
    """Run the fixed Surveyor -> Analyst -> Red-Team pipeline."""
    t0 = time.perf_counter()
    res = AgentRunResult(
        case_id=case.case_id,
        category=case.category,
        subcategory=case.subcategory,
        gt_device=case.faulty_device,
        system=ARCHITECTURE_VERSION,
        model=model_name,
        architecture_version=ARCHITECTURE_VERSION,
    )
    chat_fn = chat_fn or chat_completion
    tool_map = dict(tool_map) if tool_map is not None else TOOL_MAP
    tool_schemas = list(tool_schemas) if tool_schemas is not None else OPENAI_TOOLS
    tool_schemas = select_tool_schemas(tool_schemas, list(tool_map.keys()))
    topology = load_topology_meta_str()
    budgets = _stage_budgets(stage_budgets, max_tool_calls)

    ledger = EvidenceLedger()
    tool_trace: List[Dict[str, Any]] = []
    dialogue_log: List[Dict[str, Any]] = []
    usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
    stage_errors: List[str] = []
    hit_cutoff = False
    survey_thesis: Dict[str, Any] = {}
    analyst_diag: Dict[str, Any] = {}
    reviewer_diag: Dict[str, Any] = {}
    resolved: Dict[str, Any] = {}
    terminal_reason = ""
    verification_status = "INCONCLUSIVE"
    verifier_rounds = 0
    verifier_calls = 0

    def extra_llm_call(system_prompt: str, user_prompt: str) -> str:
        content, _calls, pt, ct, tt = chat_fn(
            model_name,
            [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            tools=None,
        )
        pt_i, ct_i = int(pt or 0), int(ct or 0)
        tt_i = int(tt or 0) or (pt_i + ct_i)
        usage["prompt_tokens"] += pt_i
        usage["completion_tokens"] += ct_i
        usage["total_tokens"] += tt_i
        return str(content or "").strip()

    def run_stage(
        actor: str,
        title: str,
        round_no: int,
        system_prompt: str,
        user_prompt: str,
        final_instruction: str,
        budget: int,
    ) -> Dict[str, Any]:
        nonlocal hit_cutoff
        try:
            out = run_react_worker(
                role=title,
                actor=actor,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                final_instruction=final_instruction,
                model_name=model_name,
                chat_fn=chat_fn,
                tool_map=tool_map,
                tool_schemas=tool_schemas,
                ledger=ledger,
                tool_trace=tool_trace,
                round_no=round_no,
                max_tool_calls=budget,
                max_llm_steps=max_stage_steps,
            )
        except Exception as exc:
            stage_errors.append(f"{actor}: {type(exc).__name__}: {exc}")
            out = {
                "role": title,
                "actor": actor,
                "content": "",
                "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
                "steps": 0,
                "calls_used": 0,
                "new_evidence_ids": [],
                "exhausted": False,
                "error": f"{type(exc).__name__}: {exc}",
            }
        add_usage(usage, out.get("usage") or {})
        if out.get("exhausted"):
            hit_cutoff = True
        return out

    try:
        # Stage 1: broad evidence gathering and first-line localisation.
        surveyor_out = run_stage(
            "surveyor",
            "Field Surveyor",
            1,
            SURVEYOR_RELAY_PROMPT,
            (
                f"Incident Symptom:\n{case.symptom}\n\nTopology Metadata:\n{topology}\n\n"
                f"Your stage allowance is {budgets[0]} read-only laboratory calls. "
                "Collect evidence, localise, and return the required survey JSON."
            ),
            (
                "Return only the required survey JSON with survey_summary, suspects, "
                "ruled_out, and working_thesis citing real evidence IDs from this run."
            ),
            budgets[0],
        )
        survey_content = str(surveyor_out.get("content") or "")
        survey_parsed = parse_json_object(survey_content)
        survey_raw = (
            survey_parsed.get("working_thesis")
            if isinstance(survey_parsed.get("working_thesis"), dict)
            else survey_parsed
        )
        survey_thesis, survey_error, survey_invalid = _normalize_diagnosis(survey_raw, ledger)
        dialogue_log.append({
            "role": "Field Surveyor",
            "actor": "surveyor",
            "stage": 1,
            "content": survey_content,
            "working_thesis": survey_thesis,
            "validation_error": survey_error,
            "invalid_evidence_ids": survey_invalid,
            "calls": surveyor_out.get("calls_used", 0),
            "budget": budgets[0],
            "steps": surveyor_out.get("steps", 0),
            "exhausted": bool(surveyor_out.get("exhausted")),
            "error": surveyor_out.get("error"),
            "architecture_version": ARCHITECTURE_VERSION,
        })

        # Stage 2: correct/confirm mechanism using the full raw ledger plus fresh probes.
        raw_for_analyst = (
            ledger.render_records(ledger.ids()) if len(ledger) else "(The shared ledger is empty.)"
        )
        analyst_out = run_stage(
            "mechanism_analyst",
            "Mechanism Analyst",
            2,
            ANALYST_RELAY_PROMPT,
            (
                f"Incident Symptom:\n{case.symptom}\n\nTopology Metadata:\n{topology}\n\n"
                f"FIELD SURVEYOR REPORT (untrusted handoff; raw output below is authoritative):\n"
                f"{survey_content or '(Surveyor produced no report.)'}\n\n"
                f"SHARED RAW EVIDENCE LEDGER (verbatim, global evidence IDs):\n{raw_for_analyst}\n\n"
                f"You may make up to {budgets[1]} additional read-only calls. "
                "Verify or reject the working thesis, establish the exact mechanism and router, "
                "then output ONLY the strict final-proposal diagnosis JSON with real evidence IDs."
            ),
            (
                "Output only the strict diagnosis JSON for the mechanism and root router, "
                "citing real global evidence IDs from the shared ledger."
            ),
            budgets[1],
        )
        analyst_content = str(analyst_out.get("content") or "")
        analyst_parsed = parse_json_object(analyst_content)
        if isinstance(analyst_parsed.get("diagnosis"), dict):
            analyst_parsed = analyst_parsed["diagnosis"]
        analyst_diag, analyst_error, analyst_invalid = _normalize_diagnosis(
            analyst_parsed, ledger
        )
        analyst_entry: Dict[str, Any] = {
            "role": "Mechanism Analyst",
            "actor": "mechanism_analyst",
            "stage": 2,
            "content": analyst_content,
            "diagnosis": analyst_diag,
            "validation_error": analyst_error,
            "invalid_evidence_ids": analyst_invalid,
            "calls": analyst_out.get("calls_used", 0),
            "budget": budgets[1],
            "steps": analyst_out.get("steps", 0),
            "exhausted": bool(analyst_out.get("exhausted")),
            "error": analyst_out.get("error"),
            "architecture_version": ARCHITECTURE_VERSION,
        }
        dialogue_log.append(analyst_entry)

        # One no-tool repair is allowed only for a malformed/ungrounded Analyst JSON.
        if not analyst_diag and repair_analyst and analyst_content and len(ledger):
            raw_now = ledger.render_records(ledger.ids())
            repaired_content = extra_llm_call(
                ANALYST_RELAY_PROMPT,
                (
                    f"Incident Symptom:\n{case.symptom}\n\nTopology Metadata:\n{topology}\n\n"
                    f"SHARED RAW EVIDENCE LEDGER:\n{raw_now}\n\n"
                    f"Your previous answer was rejected: {analyst_error or 'malformed JSON'}\n"
                    f"Previous answer:\n{analyst_content[:2500]}\n\n"
                    "Return ONLY the corrected strict diagnosis JSON citing at least one real "
                    "global evidence ID from the ledger above."
                ),
            )
            analyst_parsed_2 = parse_json_object(repaired_content)
            if isinstance(analyst_parsed_2.get("diagnosis"), dict):
                analyst_parsed_2 = analyst_parsed_2["diagnosis"]
            analyst_diag, analyst_error_2, analyst_invalid_2 = _normalize_diagnosis(
                analyst_parsed_2, ledger
            )
            analyst_entry["diagnosis"] = analyst_diag
            analyst_entry["invalid_evidence_ids"] = analyst_invalid_2
            analyst_entry["validation_error"] = analyst_error_2
            if not analyst_diag:
                analyst_entry["validation_error"] = analyst_error_2 or analyst_error
                analyst_entry["invalid_evidence_ids"] = analyst_invalid_2
            analyst_entry["repair_attempt"] = {
                "content": repaired_content,
                "diagnosis": analyst_diag,
                "validation_error": analyst_error_2,
                "invalid_evidence_ids": analyst_invalid_2,
            }

        # Stage 3: adversarial audit with revision authority and a small fresh-check budget.
        if analyst_diag:
            proposal = analyst_diag
            proposal_source = "analyst"
        elif survey_thesis:
            proposal = survey_thesis
            proposal_source = "surveyor_fallback"
        else:
            proposal = {}
            proposal_source = "none"

        reviewer_content = ""
        reviewer_decision = ""
        reviewer_reason = ""
        reviewer_challenges: List[str] = []
        reviewer_error = ""
        if proposal or len(ledger):
            verifier_rounds = 1
            raw_all = ledger.render_records(ledger.ids()) if len(ledger) else "(empty ledger)"
            proposal_txt = json.dumps(proposal, ensure_ascii=False, indent=2) if proposal else "(none)"
            reviewer_out = run_stage(
                "red_team",
                "Red-Team Reviewer",
                3,
                REDTEAM_RELAY_PROMPT,
                (
                    f"Incident Symptom:\n{case.symptom}\n\nTopology Metadata:\n{topology}\n\n"
                    f"PROPOSED DIAGNOSIS TO AUDIT (untrusted claim; source={proposal_source}):\n"
                    f"{proposal_txt}\n\n"
                    f"SHARED RAW EVIDENCE LEDGER (authoritative, verbatim; includes all prior "
                    f"and any new checks):\n{raw_all}\n\n"
                    f"You may make up to {budgets[2]} fresh read-only calls that could change "
                    "the decision. Audit adversarially, then return ONLY the strict reviewer "
                    "verdict JSON with decision, reason, challenges and final_diagnosis."
                ),
                (
                    "Return only the required strict JSON with decision UPHOLD, REVISE or "
                    "INCONCLUSIVE, reason, challenges, and final_diagnosis when applicable."
                ),
                budgets[2],
            )
            reviewer_content = str(reviewer_out.get("content") or "")
            parsed_review = parse_json_object(reviewer_content)
            reviewer_decision = str(parsed_review.get("decision") or "").strip().upper()
            reviewer_reason = str(parsed_review.get("reason") or "").strip()
            raw_challenges = parsed_review.get("challenges")
            if isinstance(raw_challenges, (list, tuple)):
                reviewer_challenges = [str(x)[:500] for x in raw_challenges[:8] if str(x).strip()]
            elif raw_challenges:
                reviewer_challenges = [str(raw_challenges)[:500]]
            rev_raw = parsed_review.get("final_diagnosis")
            if not isinstance(rev_raw, dict):
                rev_raw = parsed_review.get("diagnosis")
            if not isinstance(rev_raw, dict) and parsed_review.get("faulty_device"):
                rev_raw = parsed_review
            reviewer_diag, reviewer_error, reviewer_invalid = _normalize_diagnosis(
                rev_raw if isinstance(rev_raw, dict) else {}, ledger
            )
            # Either an explicit INCONCLUSIVE verdict or a final_diagnosis whose
            # category is the INCONCLUSIVE abstention placeholder is legitimate
            # reviewer abstention. Some models set decision=REVISE to reject the
            # proposal while using that placeholder for the replacement. It is
            # not a malformed diagnosis; keep the fallback separately visible.
            raw_review_category = (
                str(rev_raw.get("fault_category") or "").strip().upper()
                if isinstance(rev_raw, dict) else ""
            )
            reviewer_abstained = (
                reviewer_decision == "INCONCLUSIVE"
                or raw_review_category == "INCONCLUSIVE"
            )
            if reviewer_abstained:
                reviewer_diag = {}
                reviewer_error = ""
                reviewer_invalid = []
            verifier_calls = sum(
                1 for tr in tool_trace if tr.get("actor") == "red_team"
            )
            dialogue_log.append({
                "role": "Red-Team Reviewer",
                "actor": "red_team",
                "stage": 3,
                "content": reviewer_content,
                "decision": reviewer_decision,
                "reason": reviewer_reason,
                "challenges": reviewer_challenges,
                "final_diagnosis": reviewer_diag,
                "validation_error": reviewer_error,
                "invalid_evidence_ids": reviewer_invalid,
                "abstained": reviewer_abstained,
                "fresh_calls": verifier_calls,
                "budget": budgets[2],
                "steps": reviewer_out.get("steps", 0),
                "exhausted": bool(reviewer_out.get("exhausted")),
                "error": reviewer_out.get("error"),
                "architecture_version": ARCHITECTURE_VERSION,
            })

            if reviewer_decision == "REVISE" and reviewer_diag:
                resolved = reviewer_diag
                verification_status = "REVISED"
                terminal_reason = "red_team_revision"
            elif reviewer_abstained and proposal:
                # Keep the audited proposal, but mark it as an unverified
                # fallback whenever the reviewer explicitly declined to ground
                # a replacement (with INCONCLUSIVE or REVISE plus placeholder).
                resolved = proposal
                verification_status = "INCONCLUSIVE_REVIEW_FALLBACK"
                terminal_reason = "red_team_inconclusive_fallback"
            elif reviewer_decision == "UPHOLD" and reviewer_diag:
                resolved = reviewer_diag
                if proposal and (
                    reviewer_diag.get("faulty_device") != proposal.get("faulty_device")
                    or reviewer_diag.get("fault_category") != proposal.get("fault_category")
                ):
                    verification_status = "REVISED"
                    terminal_reason = "red_team_uphold_with_revised_labels"
                else:
                    verification_status = "UPHELD"
                    terminal_reason = "red_team_upheld"
            elif reviewer_decision == "UPHOLD" and proposal:
                # Explicit UPHOLD with a missing/malformed restatement: retain the
                # audited proposal, but record that final JSON was not returned.
                resolved = proposal
                verification_status = "UPHELD"
                terminal_reason = "red_team_upheld_proposal"
                reviewer_error = reviewer_error or "UPHOLD did not include a valid final_diagnosis restatement."
            elif reviewer_decision == "REVISE" and proposal:
                resolved = proposal
                verification_status = "REVIEW_INVALID_FALLBACK"
                terminal_reason = "red_team_revision_invalid_fallback"
                reviewer_error = reviewer_error or "REVISE did not include a valid grounded final_diagnosis."
            elif proposal:
                resolved = proposal
                verification_status = "INCONCLUSIVE_REVIEW_FALLBACK"
                terminal_reason = "red_team_inconclusive_fallback"
                if not reviewer_abstained:
                    reviewer_error = reviewer_error or "Reviewer could not establish a grounded diagnosis."
            elif reviewer_diag and reviewer_decision in ("REVISE", "UPHOLD"):
                resolved = reviewer_diag
                verification_status = "REVISED" if reviewer_decision == "REVISE" else "UPHELD"
                terminal_reason = "red_team_recovered_valid_diagnosis"
            else:
                terminal_reason = "no_grounded_diagnosis"
                verification_status = "INCONCLUSIVE"
            if reviewer_out.get("error"):
                reviewer_error = reviewer_error or reviewer_out["error"]
            if reviewer_error:
                dialogue_log[-1]["validation_error"] = reviewer_error
                if not res.error:
                    res.error = f"Red-team reviewer issue: {reviewer_error}"
        else:
            terminal_reason = "no_grounded_diagnosis"
            verification_status = "INCONCLUSIVE"

        if not resolved:
            terminal_reason = terminal_reason or "no_grounded_diagnosis"
            verification_status = "INCONCLUSIVE"
        if stage_errors and resolved:
            res.error = "Recovered stage error(s): " + "; ".join(stage_errors)
        elif stage_errors:
            res.error = "; ".join(stage_errors)
    except Exception as exc:
        res.error = f"{type(exc).__name__}: {exc}"
        verification_status = "INCONCLUSIVE"
        terminal_reason = "exception"
    finally:
        res.prediction = resolved
        res.raw_output = json.dumps(resolved, ensure_ascii=False) if resolved else ""
        res.prompt_tokens = usage["prompt_tokens"]
        res.completion_tokens = usage["completion_tokens"]
        res.total_tokens = usage["total_tokens"] or (
            res.prompt_tokens + res.completion_tokens
        )
        res.tool_trace = tool_trace
        res.tool_calls_count = len(tool_trace)
        res.verifier_tool_calls = sum(1 for tr in tool_trace if tr.get("actor") == "red_team")
        res.discovery_tool_calls = len(tool_trace) - res.verifier_tool_calls
        res.verifier_local_reads = 0
        res.dialogue_log = dialogue_log
        res.verifier_rounds = verifier_rounds
        res.hit_cutoff = hit_cutoff
        res.verification_status = verification_status
        res.terminal_reason = terminal_reason or ("exception" if res.error else "")
        res.evidence_count = len(ledger)
        res.evidence_ledger = ledger.to_dicts()
        res.latency_s = round(time.perf_counter() - t0, 3)
    return res


run_multi_agent_diagnostic_relay = run_multi_agent_relay
