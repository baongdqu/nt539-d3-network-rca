import json
import re
from src.config import MODEL_PRICING_PER_1M, VALID_ROUTERS
from src.schemas import AgentRunResult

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
    return res
