import sys
import time
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.agents.multi_agent import run_multi_agent
from src.agents.oneshot import run_oneshot
from src.agents.single_agent import run_single_agent
from src.config import CHARTS_DIR, MODELS, RESULTS_DIR
from src.evaluator import evaluate_run
from src.faults import get_all_fault_cases
from src.lab_exec import lab_health_check

st.set_page_config(page_title="NT539 D3 - Network RCA Agent Demo", layout="wide")
st.title("NT539.R11 · D3: Single-Agent vs Multi-Agent Network RCA")

tab_live, tab_bench = st.tabs(["Live Lab Demo", "Benchmark Results & Charts"])

with tab_live:
    cases = get_all_fault_cases()
    show_gt_before = st.checkbox("Hiện đáp án Ground Truth trước khi chạy", value=False)
    case_map = {
        (
            f"{c.case_id} | {c.category} ({c.subcategory}) [GT: {c.faulty_device}]"
            if show_gt_before
            else f"{c.case_id} | {c.category}"
        ): c
        for c in cases
    }

    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        selected_label = st.selectbox("Chọn kịch bản sự cố (40 Benchmark Cases):", list(case_map.keys()))
    with col2:
        selected_model = st.selectbox("LLM Backbone:", MODELS)
    with col3:
        selected_systems = st.multiselect(
            "Kiến trúc chạy so sánh:",
            ["oneshot", "single_agent", "multi_agent"],
            default=["single_agent", "multi_agent"],
        )

    case = case_map[selected_label]
    st.info(f"**Triệu chứng (Symptom):** {case.symptom}")

    if st.button("Inject Fault & Run Live Diagnosis", type="primary"):
        if not selected_systems:
            st.warning("Vui lòng chọn ít nhất một kiến trúc để chạy chẩn đoán.")
            st.stop()

        with st.status("Đang kiểm tra Lab & Gieo lỗi thật vào Containerlab...", expanded=True) as status:
            if not lab_health_check(wait_sec=8):
                st.error("Lab chưa sẵn sàng. Hãy chạy `containerlab deploy -t lab/topology.clab.yml`.")
                st.stop()
            case.inject_fn()
            time.sleep(2.5 if case.category in ("OSPF_Error", "BGP_Error") else 1.0)
            st.write(f"Đã gieo lỗi `{case.case_id}` lên Lab.")

            results = {}
            try:
                runners = {"oneshot": run_oneshot, "single_agent": run_single_agent, "multi_agent": run_multi_agent}
                for sys_name in selected_systems:
                    st.write(f"Đang chạy `{sys_name}` với `{selected_model}`...")
                    res = evaluate_run(runners[sys_name](case, selected_model))
                    results[sys_name] = res
            finally:
                st.write("Đang revert cấu hình Lab về trạng thái sạch...")
                case.revert_fn()
                lab_health_check(wait_sec=25)
            status.update(label="Hoàn tất chẩn đoán & revert Lab sạch sẽ!", state="complete")

        st.success(f"**Ground Truth:** `{case.faulty_device}` · `{case.category}/{case.subcategory}` — {case.ground_truth_explanation}")

        cols = st.columns(len(results))
        for col, (sys_name, res) in zip(cols, results.items()):
            with col:
                badge = "PASS" if res.strict_joint_correct else "FAIL"
                st.subheader(f"{sys_name} [{badge}]")
                if res.error:
                    st.error(f"Lỗi thực thi: {res.error}")
                m1, m2, m3 = st.columns(3)
                m1.metric("Tokens", res.total_tokens)
                m2.metric("Latency (s)", res.latency_s)
                m3.metric("Tools", res.tool_calls_count)
                st.json(res.prediction)
                if res.dialogue_log:
                    with st.expander("Multi-Agent Dialogue (Planner ↔ Investigator ↔ Verifier)", expanded=True):
                        for entry in res.dialogue_log:
                            role = entry.get("role", "")
                            if role == "Planner":
                                st.markdown(f"**[Planner · Turn {entry.get('turn')}]** `{entry.get('action')}`: {entry.get('content')}")
                            elif role == "Investigator":
                                st.markdown(f"**[Investigator · Round {entry.get('round')}]**: {entry.get('content')}")
                            elif role == "Verifier":
                                st.markdown(f"**[Verifier · Round {entry.get('round')}]** `{entry.get('verdict')}`: {entry.get('reason')}")
                with st.expander("CLI Tool Trace"):
                    st.json(res.tool_trace)

with tab_bench:
    summary_file = RESULTS_DIR / "summary_stats.json"
    if summary_file.exists():
        st.subheader("Bảng tổng hợp số liệu Benchmark")
        df_sum = pd.read_json(summary_file)
        st.dataframe(df_sum, width="stretch")
    else:
        st.warning("Chưa có `results/summary_stats.json`. Hãy chạy `py -3 scripts/analyze_and_plot.py`.")

    mcn_file = RESULTS_DIR / "mcnemar_stats.json"
    if mcn_file.exists():
        st.subheader("Kiểm định cặp McNemar (Single-Agent vs Multi-Agent)")
        st.dataframe(pd.read_json(mcn_file), width="stretch")

    ver_file = RESULTS_DIR / "verifier_impact.json"
    if ver_file.exists():
        st.subheader("Phân tích Verifier (Multi-Agent) theo số vòng kiểm chứng thực tế")
        st.dataframe(pd.read_json(ver_file), width="stretch")
        st.caption(
            "Not Verified (vr=0): Planner hết ngân sách trước khi FINALIZE nên đi thẳng FORCE_FINAL, "
            "chưa từng đến Verifier — không phải được duyệt vòng 1. Đây là thống kê mô tả có selection bias, "
            "không phải bằng chứng nhân quả Verifier làm tăng độ chính xác."
        )

    if CHARTS_DIR.exists():
        for img in sorted(CHARTS_DIR.glob("*.png")):
            st.image(str(img), caption=img.name, width="stretch")
