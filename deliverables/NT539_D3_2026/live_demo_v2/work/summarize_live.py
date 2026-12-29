import json
from pathlib import Path

work = Path(__file__).resolve().parent
d = json.loads((work / "live_6arch_results.json").read_text(encoding="utf-8"))
print("CASE:", d["case"]["case_id"], d["case"]["category"], d["case"]["subcategory"], "GT=", d["case"]["faulty_device"])
print("BASELINE_PING_RC:", d["baseline_ping"]["returncode"], "FAULT_PING_RC:", d["fault_ping"]["returncode"], "RECOVERED:", d["recovered_healthy"])
print("\n--- 6 ARCHITECTURES LIVE ON OSPF-06 ---")
for r in d["runs"]:
    p = r.get("prediction") or {}
    print(
        f"{r['system']:<22} | pred=({p.get('faulty_device')}, {p.get('fault_category')}) | "
        f"strict={str(r['strict_joint_correct']):<5} | tools={r['tool_calls_count']:<2} | "
        f"tok={r['total_tokens']:<6} | cost=${r['cost_usd']:.5f} | lat={r['latency_s']}s | wall={r['wall_s']}s"
    )
    # Show first 3 tool calls and last conclusion
    tt = r.get("tool_trace") or []
    for i, t in enumerate(tt[:5]):
        tool_name = t.get("tool") or t.get("name")
        args = t.get("args") or t.get("arguments") or {}
        print(f"    tool[{i+1}]: {tool_name}({args})")
    if len(tt) > 5:
        print(f"    ... (+{len(tt)-5} more tool calls)")
