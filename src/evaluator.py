import json
import re
from typing import Any
from src.config import MODEL_PRICING_PER_1M, VALID_ROUTERS
from src.schemas import AgentRunResult

# The six fields promised in the proposal's structured diagnosis contract.
# V2-V4 also emit evidence_ids; extra provenance fields are allowed.
REQUIRED_PREDICTION_FIELDS = (
    "faulty_device",
    "fault_category",
    "fault_subcategory",
    "root_cause_explanation",
    "evidence_commands",
    "recommended_fix",
)

# These are observable failure *signals*, not causal diagnoses. A failed run can
# carry several signals at once. They complement (and do not overwrite) the
# legacy single-label failure_modes field used by the frozen benchmark.
FAILURE_SIGNAL_CODES = (
    "API_OR_PARSE_ERROR",
    "STATIC_DIAGNOSIS_MISMATCH",
    "BUDGET_EXHAUSTED",
    "EARLY_STOP_MISDIAGNOSIS",
    "REPEATED_IDENTICAL_TOOL_CALL",
    "GROUND_TRUTH_DEVICE_NOT_PROBED",
    "VERIFIER_ACCEPTED_WRONG_DIAGNOSIS",
)

CATEGORY_ALIASES = {
    "physical_link": "Physical_Link",
    "physical": "Physical_Link",
    "link": "Physical_Link",
    "ospf_error": "OSPF_Error",
    "ospf": "OSPF_Error",
    "bgp_error": "BGP_Error",
    "bgp": "BGP_Error",
    "acl_error": "ACL_Error",
    "acl": "ACL_Error",
    "interface_ip_error": "Interface_IP_Error",
    "interface_error": "Interface_IP_Error",
    "interface": "Interface_IP_Error",
}


def normalize_device(dev: str) -> str:
    if not isinstance(dev, str):
        return ""
    d = dev.strip().upper()
    matches = {m for m in re.findall(r"\bR\d+\b", d) if m in VALID_ROUTERS}
    if len(matches) == 1:
        return next(iter(matches))
    return ""


def normalize_category(cat: str) -> str:
    if not isinstance(cat, str):
        return ""
    key = cat.strip().lower().replace(" ", "_").replace("-", "_")
    return CATEGORY_ALIASES.get(key, cat.strip())


def normalize_subcategory(label: object) -> str:
    """Case/punctuation-insensitive comparison key for free-form subtype labels."""
    if not isinstance(label, str):
        return ""
    return re.sub(r"[^a-z0-9]+", "_", label.strip().lower()).strip("_")


def audit_prediction_contract(prediction: Any) -> tuple[bool, list[str]]:
    """Validate the proposal's six-field output contract without judging semantics."""
    if not isinstance(prediction, dict):
        return False, ["prediction_not_object"]
    issues = [f"missing:{name}" for name in REQUIRED_PREDICTION_FIELDS if name not in prediction]
    for name in ("faulty_device", "fault_category", "fault_subcategory",
                 "root_cause_explanation", "recommended_fix"):
        if name in prediction and (not isinstance(prediction[name], str) or not prediction[name].strip()):
            issues.append(f"invalid_text:{name}")
    if "evidence_commands" in prediction:
        evidence = prediction["evidence_commands"]
        if not isinstance(evidence, list) or not evidence:
            issues.append("invalid_list:evidence_commands")
        elif any(not isinstance(item, str) or not item.strip() for item in evidence):
            issues.append("invalid_items:evidence_commands")
    return not issues, issues


def diagnose_failure_signals(res: AgentRunResult) -> list[str]:
    """Return evidence-grounded signals for a failed run; never assign causality.

    The older ``failure_modes`` label is deliberately left untouched. In
    particular, cumulative prompt tokens are not treated as proof of context
    bloat, and a Verifier being called is not treated as proof of an infinite
    loop. Exact duplicate calls are required for the loop signal.
    """
    if res.strict_joint_correct:
        return []
    if res.error or not isinstance(res.prediction, dict) or not res.prediction:
        return ["API_OR_PARSE_ERROR"]
    if res.system == "oneshot":
        return ["STATIC_DIAGNOSIS_MISMATCH"]

    signals = ["BUDGET_EXHAUSTED" if res.hit_cutoff else "EARLY_STOP_MISDIAGNOSIS"]
    if _has_repeated_tool_calls(res.tool_trace):
        signals.append("REPEATED_IDENTICAL_TOOL_CALL")
    checked = {
        normalize_device(str((t.get("args") or {}).get("node") or (t.get("args") or {}).get("src") or ""))
        for t in res.tool_trace
    }
    if res.gt_device not in checked:
        signals.append("GROUND_TRUTH_DEVICE_NOT_PROBED")
    status = str(res.verification_status or "").upper()
    if res.system in ("multi_agent_v2", "multi_agent_v4_relay") and status in ("APPROVED", "UPHELD"):
        signals.append("VERIFIER_ACCEPTED_WRONG_DIAGNOSIS")
    return signals


def compute_cost_usd(model: str, prompt_tokens: int, completion_tokens: int) -> float:
    in_price, out_price = MODEL_PRICING_PER_1M.get(model, (0.0, 0.0))
    return round((prompt_tokens * in_price + completion_tokens * out_price) / 1_000_000.0, 6)


def _has_repeated_tool_calls(tool_trace: list[dict]) -> bool:
    seen: dict[str, int] = {}
    for t in tool_trace:
        sig = f"{t.get('tool')}:{json.dumps(t.get('args') or {}, sort_keys=True)}"
        seen[sig] = seen.get(sig, 0) + 1
        if seen[sig] >= 2:
            return True
    return False


def evaluate_run(res: AgentRunResult) -> AgentRunResult:
    pred_dev = normalize_device(res.prediction.get("faulty_device", ""))
    pred_cat = normalize_category(res.prediction.get("fault_category", ""))

    res.top1_device_correct = (pred_dev == res.gt_device)
    res.root_cause_correct = (pred_cat == res.category)
    res.strict_joint_correct = res.top1_device_correct and res.root_cause_correct
    res.cost_usd = compute_cost_usd(res.model, res.prompt_tokens, res.completion_tokens)
    res.prediction_contract_valid, res.prediction_contract_issues = audit_prediction_contract(res.prediction)
    res.subcategory_exact_correct = (
        normalize_subcategory(res.prediction.get("fault_subcategory", ""))
        == normalize_subcategory(res.subcategory)
    )

    checked_devices = {
        normalize_device(str((t.get("args") or {}).get("node") or (t.get("args") or {}).get("src") or ""))
        for t in res.tool_trace
    }
    if res.system == "oneshot":
        res.evidence_backed_correct = res.strict_joint_correct
    else:
        res.evidence_backed_correct = res.strict_joint_correct and (res.gt_device in checked_devices)

    # Failure Modes are recorded ONLY when the diagnosis failed (strict_joint_correct == False)
    modes = []
    if not res.strict_joint_correct:
        has_loop = _has_repeated_tool_calls(res.tool_trace) or (res.system == "multi_agent" and res.verifier_rounds >= 3)
        if res.error or not res.prediction:
            modes.append("Tool_Or_Parse_Error")
        elif res.hit_cutoff and has_loop:
            modes.append("Infinite_Loop")
        elif res.hit_cutoff:
            modes.append("Budget_Exhausted")
        elif res.system != "oneshot" and res.tool_calls_count <= 2:
            modes.append("Premature_Conclusion")
        elif res.system == "multi_agent" and (res.verifier_rounds >= 3 or res.gt_device not in checked_devices):
            modes.append("Coordination_Failure")
        elif res.prompt_tokens > 25000 or (res.system != "oneshot" and res.tool_calls_count >= 10):
            modes.append("Context_Bloat")
        else:
            modes.append("Misdiagnosis_Reasoning")

    res.failure_modes = modes
    res.failure_signals = diagnose_failure_signals(res)
    return res
