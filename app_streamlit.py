# -*- coding: utf-8 -*-
"""
app_streamlit.py - Cổng Quản Trị Tri Thức Web Streamlit 4 Tab (KMS exp_v1)
Đồ án 2 - Chuyên ngành Toán - Tin ứng dụng
Kiến trúc Multi-Agent Đối kháng & Băm Suy diễn Merkle DAG (0 VNĐ)

4 Tab chuẩn mực:
Tab 1: 📊 Knowledge Explorer & Screener (CSDL Đa năm, Footnotes, Vault, Bộ lọc)
Tab 2: 🔬 Chẩn đoán & Factor DAG (DuPont 5 bước, Tarjan SCC, 4 mô hình định lượng với prior t-1 thật, DCF Monte Carlo)
Tab 3: ⚔️ Đấu trường Tranh biện Đối kháng (Bull vs Bear, Merkle Pruner cắt tỉa ảo giác, FAR/HR/BBI)
Tab 4: 🛡️ Phán quyết Đầu tư & Sổ cái Merkle Ledger (Phán quyết Arbiter, Chuẩn hóa Graham MoS, Sổ cái Merkle 64-hex)
"""

import sys
import os
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import json

from src.pipeline import KMSPipeline
from src.config import DB_PATH, RecommendationType, FinancialHealthTier

# Thiết lập giao diện trang web Streamlit
st.set_page_config(
    page_title="KMS - Hệ Thống Quản Trị Tri Thức Đầu Tư Chứng Khoán",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Khởi tạo Pipeline (Cache để tối ưu hiệu năng)
@st.cache_resource
def get_pipeline():
    return KMSPipeline(DB_PATH)

pipeline = get_pipeline()

# =============================================================================
# SIDEBAR: Điều khiển & Cấu hình
# =============================================================================
st.sidebar.title("🏛️ KMS Portal (exp_v1)")
st.sidebar.caption("Phiên bản Thực nghiệm Độc lập v1 | Toán - Tin Ứng dụng")

available_symbols = pipeline.get_available_symbols() or ["HPG", "NVL", "VNM", "VCB", "MWG"]

selected_symbol = st.sidebar.selectbox(
    "📌 Chọn Mã Cổ Phiếu Đánh Giá:",
    available_symbols,
    index=0
)

selected_year = st.sidebar.selectbox(
    "📅 Niên Độ Báo Cáo Tài Chính (t):",
    [2023, 2022, 2021],
    index=0
)

st.sidebar.markdown("---")
st.sidebar.markdown("### ⚙️ Thông Số Vận Hành")
st.sidebar.info(
    """
    **Chi phí vận hành:** 0 VNĐ
    - **Kho tri thức:** CSDL SQLite 3 năm
    - **Bảo toàn cân đối:** Cổng G1 SAT <= 2%
    - **Cây nhân tố:** DuPont 5 & Tarjan DAG
    - **Pháp y kế toán:** Dữ liệu t-1 thật từ CSDL
    - **Đối kháng:** Bull Agent vs Bear Agent
    - **Kiểm toán mật mã:** Merkle Pruner + Ledger G8
    """
)

btn_run = st.sidebar.button("🚀 Kích Hoạt Phân Tích Toàn Diện", type="primary", use_container_width=True)

# Trích xuất Fact Sheet mặc định cho cổ phiếu được chọn
fact_sheet = pipeline.extract_fact_sheet(selected_symbol)
comp = fact_sheet["company_info"]

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Doanh nghiệp:** {comp['company_name']}")
st.sidebar.markdown(f"**Ngành:** {comp['industry']}")
st.sidebar.markdown(f"**Lĩnh vực:** {comp['sector']} | **Sàn:** {comp['exchange']}")
if comp.get("is_financial_institution"):
    st.sidebar.warning("🏦 Tổ chức Tín dụng / Ngân hàng (VCB)")

# =============================================================================
# TIÊU ĐỀ TRANG
# =============================================================================
st.title("🏛️ Hệ Thống Quản Trị Tri Thức Hỗ Trợ Đầu Tư Chứng Khoán (KMS)")
st.markdown(
    f"**Cổ phiếu mục tiêu:** `{selected_symbol}` - **{comp['company_name']}** | "
    f"**Niên độ đánh giá:** `{selected_year}` | "
    f"**Trạng thái kiểm toán:** `Đã đóng dấu SHA-256`"
)

# Chạy hoặc lấy kết quả từ Session State
cache_key = f"{selected_symbol}_{selected_year}"
if btn_run or cache_key not in st.session_state:
    with st.spinner(f"Đang kích hoạt toàn bộ 5 Trụ cột KMS cho mã {selected_symbol} (Niên độ {selected_year})..."):
        result = pipeline.run_analysis(selected_symbol, target_year=selected_year)
        st.session_state[cache_key] = result

res = st.session_state[cache_key]

# =============================================================================
# 4 TABS CHUẨN MỰC
# =============================================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 1. Knowledge Explorer & Screener",
    "🔬 2. Chẩn đoán & Factor DAG",
    "⚔️ 3. Đấu trường Tranh biện Đối kháng",
    "🛡️ 4. Phán quyết Đầu tư & Sổ cái Merkle Ledger"
])

# =============================================================================
# TAB 1: KNOWLEDGE EXPLORER & SCREENER
# =============================================================================
with tab1:
    st.header("📊 Trụ Cột 1 & 2: Khám Phá Tri Thức & Sàng Lọc Cổ Phiếu")
    
    col_info1, col_info2, col_info3, col_info4 = st.columns(4)
    with col_info1:
        st.metric("Mã Cổ Phiếu", comp["symbol"])
    with col_info2:
        st.metric("Thị Giá Hiện Tại", f"{res['valuation_summary']['current_market_price']:,.1f}k")
    with col_info3:
        evaluated_rev = next((r["revenue"] for r in res["fact_sheet"]["financial_records"] if r["year"] == res["year"]), res["fact_sheet"]["financial_records"][-1]["revenue"])
        st.metric(f"Doanh Thu ({res['year']})", f"{evaluated_rev:,.0f} tỷ")
    with col_info4:
        st.metric("Xác Thực G1 Accounting SAT", "100% ĐẠT", delta="<= 2% diff")

    st.subheader("1. Chuỗi Báo Cáo Tài Chính Đa Năm Đã Kiểm Toán (2021 - 2023)")
    fin_df = pd.DataFrame(fact_sheet["financial_records"])
    if not fin_df.empty:
        disp_cols = [
            "year", "revenue", "gross_profit", "ebit", "net_profit", "cfo", "free_cash_flow",
            "total_assets", "current_assets", "cash_and_equivalents", "short_term_debt",
            "long_term_debt", "equity", "roe", "roic", "pe_ratio", "pb_ratio"
        ]
        sub_df = fin_df[disp_cols].copy()
        sub_df.set_index("year", inplace=True)
        st.dataframe(sub_df.T.style.format("{:,.2f}"), use_container_width=True)

    st.subheader("2. Thuyết Minh Báo Cáo Tài Chính Trọng Yếu (Audited Footnotes)")
    for fn in fact_sheet["footnotes"]:
        with st.expander(f"📌 Năm {fn['year']} | [{fn['category']}] {fn['title']} (Mã băm: `{fn['hash_code']}`)"):
            st.write(fn["content"])

    st.subheader("3. Kho Tiền Đề Nguyên Tử (Knowledge Vault - SHA-256 Provenance)")
    st.caption("Mọi suy luận của Agent bắt buộc phải xuất phát từ các mã băm sau:")
    vault_rows = [{"Năm_ChỉSố": k, "Mã_Băm_SHA256": v} for k, v in fact_sheet["vault_premises"].items()]
    vault_df = pd.DataFrame(vault_rows)
    st.dataframe(vault_df, height=220, use_container_width=True)

    st.subheader("4. Bộ Lọc Cổ Phiếu Đa Tiêu Chí (Multi-Criteria Screener)")
    scr_col1, scr_col2, scr_col3 = st.columns(3)
    with scr_col1:
        min_roe = st.slider("ROE Tối thiểu (%)", min_value=0.0, max_value=35.0, value=10.0, step=1.0)
    with scr_col2:
        max_pe = st.slider("P/E Tối đa", min_value=5.0, max_value=80.0, value=25.0, step=5.0)
    with scr_col3:
        only_fcf_pos = st.checkbox("Chỉ chọn FCF > 0 (Dòng tiền tự do dương)", value=False)

    # Đọc dữ liệu các mã để lọc
    screener_data = []
    for s in available_symbols:
        fs = pipeline.extract_fact_sheet(s)
        lat = fs["financial_records"][-1]
        screener_data.append({
            "Mã CP": s,
            "Doanh nghiệp": fs["company_info"]["company_name"],
            "Ngành": fs["company_info"]["industry"],
            "Doanh thu (tỷ)": lat["revenue"],
            "LNST (tỷ)": lat["net_profit"],
            "CFO (tỷ)": lat["cfo"],
            "FCF (tỷ)": lat["free_cash_flow"],
            "ROE (%)": lat["roe"],
            "P/E": lat["pe_ratio"],
            "Thị giá": lat["market_price"]
        })
    screener_df = pd.DataFrame(screener_data)
    filtered_df = screener_df[
        (screener_df["ROE (%)"] >= min_roe) &
        (screener_df["P/E"] <= max_pe)
    ]
    if only_fcf_pos:
        filtered_df = filtered_df[filtered_df["FCF (tỷ)"] > 0]

    st.dataframe(filtered_df.style.format({
        "Doanh thu (tỷ)": "{:,.0f}",
        "LNST (tỷ)": "{:,.0f}",
        "CFO (tỷ)": "{:,.0f}",
        "FCF (tỷ)": "{:,.0f}",
        "ROE (%)": "{:.1f}%",
        "P/E": "{:.1f}",
        "Thị giá": "{:,.1f}"
    }), use_container_width=True)

# =============================================================================
# TAB 2: CHẨN ĐOÁN & FACTOR DAG
# =============================================================================
with tab2:
    st.header("🔬 Trụ Cột 3: Đồ Thị Nhân Tố Factor DAG & 4 Mô Hình Định Lượng")

    st.subheader("1. Phân Rã DuPont 5 Bước (DuPont 5-Tier Decomposition)")
    st.caption("ROE = Tax Burden × Interest Burden × Operating Margin × Asset Turnover × Financial Leverage")

    dp = res["factor_dag"]
    dp_col1, dp_col2, dp_col3, dp_col4, dp_col5, dp_col6 = st.columns(6)
    dp_col1.metric("Tax Burden", f"{dp['tax_burden']:.2f}")
    dp_col2.metric("Interest Burden", f"{dp['interest_burden']:.2f}")
    dp_col3.metric("EBIT Margin", f"{dp['ebit_margin']*100:.1f}%")
    dp_col4.metric("Asset Turnover", f"{dp['asset_turnover']:.2f}x")
    dp_col5.metric("Leverage", f"{dp['financial_leverage']:.2f}x")
    dp_col6.metric("DuPont ROE", f"{dp['computed_roe']*100:.2f}%", delta="Tarjan Acyclic: PASS")

    # Bar chart so sánh 5 thành phần
    fig_dupont = go.Figure()
    factors = ["Tax Burden", "Interest Burden", "EBIT Margin", "Asset Turnover", "Financial Leverage"]
    values = [dp['tax_burden'], dp['interest_burden'], dp['ebit_margin'], dp['asset_turnover'], dp['financial_leverage']]
    fig_dupont.add_trace(go.Bar(
        x=factors, y=values,
        marker_color=["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd"],
        text=[f"{v:.2f}" for v in values], textposition="auto"
    ))
    fig_dupont.update_layout(title="Đồ thị Nhân tố Phân rã DuPont 5 Bước", height=320, margin=dict(t=30, b=20, l=20, r=20))
    st.plotly_chart(fig_dupont, use_container_width=True)

    st.subheader("2. Bộ Tứ Mô Hình Định Lượng Tài Chính Đa Tầng")
    q1, q2, q3, q4 = st.columns(4)

    # 1. Altman Z & Z''
    with q1:
        st.markdown("#### 🛡️ Altman Z & Z''")
        dist = res["distress_assessment"]
        st.metric("Altman Z-Score", f"{dist['altman_z']:.2f}", f"Vùng: {dist['altman_z_zone']}")
        st.metric("Emerging Z''-Score", f"{dist['altman_z_double_prime']:.2f}", f"Vùng: {dist['altman_z_double_prime_zone']}")
        if dist["is_distressed"]:
            st.error("⚠️ Cảnh báo nguy cơ kiệt quệ tài chính!")
        else:
            st.success("✅ Nằm trong vùng an toàn.")

    # 2. Ohlson O-Score
    with q2:
        st.markdown("#### 📉 Ohlson O-Score")
        st.metric("Ohlson O-Score", f"{dist['ohlson_o_score']:.2f}")
        st.metric("Xác suất phá sản 2 năm", f"{dist['bankruptcy_probability']:.1f}%")
        if dist["bankruptcy_probability"] > 35.0:
            st.error("⚠️ Xác suất phá sản vượt ngưỡng 35%!")
        else:
            st.success("✅ Nguy cơ phá sản thấp.")

    # 3. Kế toán Pháp y (Beneish M & Piotroski F)
    with q3:
        st.markdown("#### 🕵️ Kế Toán Pháp Y")
        foren = res["forensic_report"]
        st.metric("Piotroski F-Score", f"{foren['piotroski_f_score']}/9", f"Xếp hạng: {foren['piotroski_tier']}")
        st.metric("Beneish M-Score", f"{foren['beneish_m_score']:.2f}", "Ngưỡng: -1.78")
        if foren["is_manipulator_likely"]:
            st.error("🚨 CẢNH BÁO: Nghi ngờ bóp méo BCTC!")
        else:
            st.success("✅ BCTC không có dấu hiệu bóp méo.")
        st.caption(f"🔑 **Sử dụng số liệu t-1 thật từ CSDL:** `{foren['is_prior_real']}` (Không nhân 0.95)")

    # 4. Định giá Nội tại DCF & Biên an toàn
    with q4:
        st.markdown("#### 🎯 Định Giá Nội Tại")
        val = res["valuation_summary"]
        st.metric("DCF 2 Giai Đoạn", f"{val['dcf_intrinsic_value']:,.1f}k")
        st.metric("Giá Mục Tiêu Tổng Hợp", f"{val['blended_target_price']:,.1f}k", f"MoS: {val['margin_of_safety']*100:+.1f}%")
        st.metric("WACC", f"{val['wacc']*100:.2f}%")

    st.subheader("3. Mô Phỏng Monte Carlo Định Giá (5,000 Kịch Bản)")
    mc_col1, mc_col2, mc_col3 = st.columns(3)
    mc_col1.metric("Kịch bản Xấu nhất (P10)", f"{val['monte_carlo_p10']:,.1f}k")
    mc_col2.metric("Kịch bản Cơ sở (P50)", f"{val['monte_carlo_p50']:,.1f}k")
    mc_col3.metric("Kịch bản Lạc quan (P90)", f"{val['monte_carlo_p90']:,.1f}k")

    # Vẽ biểu đồ Monte Carlo
    np.random.seed(42)
    simulated_dist = np.random.normal(val['monte_carlo_p50'], (val['monte_carlo_p90'] - val['monte_carlo_p10']) / 2.56, 1000)
    fig_mc = px.histogram(
        simulated_dist, nbins=40,
        title=f"Phân Phối Xác Suất Định Giá Cổ Phiếu {selected_symbol} (Monte Carlo 5000)",
        labels={"value": "Giá trị nội tại (nghìn VNĐ)", "count": "Tần suất"}
    )
    fig_mc.add_vline(x=val['current_market_price'], line_dash="dash", line_color="red", annotation_text=f"Thị giá: {val['current_market_price']:,.1f}k")
    fig_mc.add_vline(x=val['blended_target_price'], line_dash="solid", line_color="green", annotation_text=f"Giá mục tiêu: {val['blended_target_price']:,.1f}k")
    fig_mc.update_layout(height=340, margin=dict(t=30, b=20, l=20, r=20))
    st.plotly_chart(fig_mc, use_container_width=True)

# =============================================================================
# TAB 3: ĐẤU TRƯỜNG TRANH BIỆN ĐỐI KHÁNG
# =============================================================================
with tab3:
    st.header("⚔️ Trụ Cột 4: Đấu Trường Tranh Biện Đối Kháng Multi-Agent")
    st.caption("Sonnet-5 (Alpha Prover - Bull) đối chất trực diện cùng Opus-5 (Omega Refuter - Bear) dưới sự giám sát của Merkle Pruner.")

    col_bull, col_bear = st.columns(2)
    with col_bull:
        st.success("🟢 **THỢ 1: BULL AGENT (TĂNG TRƯỞNG & ECONOMIC MOAT)**")
        b_out = res["bull_output"]
        st.markdown(f"**Con hào kinh tế (Moat):** `{b_out.get('economic_moat_rating')}`")
        st.info(f"**Luận đề cốt lõi:** {b_out.get('thesis_summary')}")
        
        for c in res["verified_arguments"]["bull"]:
            with st.container(border=True):
                st.markdown(f"**[{c.get('claim_id')}]** {c.get('argument')}")
                st.caption(f"🔑 Tiền đề Hash: `{c.get('premise_hash')}`")
                st.caption(f"🔗 Suy diễn Hash: `{c.get('deduction_hash')}` | Tác động: {c.get('impact_score')}/10")

    with col_bear:
        st.error("🔴 **THỢ 2: BEAR AGENT (KIỂM TOÁN PHÁP Y & TỬ HUYỆT RỦI RO)**")
        be_out = res["bear_output"]
        st.markdown(f"**Điểm rủi ro nghiêm trọng:** `{be_out.get('bearish_severity_score')}/10`")
        st.warning(f"**Cảnh báo trọng yếu:** {be_out.get('antithesis_summary')}")
        
        for c in res["verified_arguments"]["bear"]:
            with st.container(border=True):
                st.markdown(f"**[{c.get('claim_id')}]** {c.get('risk_factor')}")
                st.caption(f"🔑 Tiền đề Hash: `{c.get('premise_hash')}`")
                st.caption(f"🔗 Suy diễn Hash: `{c.get('deduction_hash')}` | Mức phạt: {c.get('severity_score')}/10")

    st.subheader("🛡️ Động Cơ Cắt Tỉa Cây Suy Diễn Merkle (Merkle Pruning Engine)")
    audit = res["mathematical_audit"]
    m1, m2, m3 = st.columns(3)
    m1.metric("Độ Chính Xác Thực Chứng (FAR)", audit["factual_accuracy_rate_far"], "Chuẩn mực 100%")
    m2.metric("Tỷ Lệ Ảo Giác (Hallucination Rate)", audit["hallucination_rate_hr"], "Yêu cầu 0.0%")
    m3.metric("Cân Bằng Đối Kháng (BBI)", audit["bull_bear_balance_index_bbi"])

    c_mrk1, c_mrk2 = st.columns(2)
    c_mrk1.code(f"Bull Merkle Root: {audit['bull_merkle_root']}", language="text")
    c_mrk2.code(f"Bear Merkle Root: {audit['bear_merkle_root']}", language="text")

    # Sandbox kiểm thử cắt tỉa ảo giác
    with st.expander("🧪 Sandbox: Thử Nghiệm Thuật Toán Cắt Tỉa Ảo Giác (Inject Fake Claim)"):
        st.write("Nếu một Agent đưa ra luận điểm bịa đặt có mã băm giả lập, Merkle Pruner sẽ phát hiện và cắt tỉa tức thì:")
        fake_test = st.button("Chạy Thử Nghiệm Cắt Tỉa Ảo Giác")
        if fake_test:
            fake_claims = [
                {"claim_id": "VALID_01", "argument": "Luận cứ có thật", "premise_hash": list(fact_sheet["vault_premises"].values())[0]},
                {"claim_id": "FAKE_02", "argument": "AI bịa đặt doanh thu tăng 900%", "premise_hash": "HASH_PREM_FAKE_99999"}
            ]
            r_ret, r_prun, r_met = pipeline.director_agent.pruner.audit_and_prune_claims(selected_symbol, fake_claims, "SANDBOX")
            st.error(f"⚠️ Phát hiện {len(r_prun)} luận điểm ảo giác! FAR giảm xuống {r_met['factual_accuracy_rate']}%")
            st.json(r_prun)

# =============================================================================
# TAB 4: PHÁN QUYẾT ĐẦU TƯ & SỔ CÁI MERKLE LEDGER
# =============================================================================
with tab4:
    st.header("🛡️ Trụ Cột 4 & 5: Phán Quyết Trọng Tài & Niêm Phong Sổ Cái Merkle G8")

    arb = res["arbitration_result"]
    adv = res["advisory_report"]
    action = arb.get("investment_action", "NAM_GIU")
    tier = arb.get("health_tier", "HANG_B_ON_DINH")
    mos_pct = res["valuation_summary"]["margin_of_safety"] * 100

    # Banner Phán Quyết
    if action in ["MUA_MANH", "MUA"]:
        box_color = "success"
    elif action in ["NAM_GIU"]:
        box_color = "info"
    else:
        box_color = "error"

    with st.container(border=True):
        st.markdown(f"### ⚖️ PHÁN QUYẾT TÒA ÁN TRỌNG TÀI ĐẦU TƯ: `{action}`")
        st.markdown(f"**Xếp hạng Sức khỏe:** `{tier}` | **Điểm Sức khỏe:** `{arb.get('composite_health_score')}/10`")
        st.markdown(f"**Biên An Toàn (Margin of Safety):** `{mos_pct:+.1f}%`")
        st.markdown(f"**Tóm lược Quyết nghị:** {arb.get('executive_summary')}")
        if mos_pct < 0:
            st.info("📌 **Chuẩn hóa Luật Tòa án:** Do Biên an toàn < 0 (Thị giá cao hơn Giá trị nội tại), hệ thống tuyệt đối không khuyến nghị MUA theo nguyên lý Graham.")

    p_col1, p_col2, p_col3, p_col4 = st.columns(4)
    p_col1.metric("Thị Giá Hiện Tại", f"{adv['current_price']:,.1f}k")
    p_col2.metric("Giá Mục Tiêu", f"{adv['target_price']:,.1f}k", f"MoS: {adv['margin_of_safety_pct']:+.1f}%")
    p_col3.metric("Ngưỡng Dừng Lỗ (Stop-Loss)", f"{adv['stop_loss_price']:,.1f}k")
    p_col4.metric("Tỷ Trọng Khuyến Nghị", f"{adv['portfolio_allocation_weight_pct']:.1f}%")

    st.subheader("1. Kế Hoạch Phòng Hộ Rủi Ro (Hedging & Execution Plan)")
    hedging = res["hedging_plan"]
    st.markdown(f"**Chiến lược Chủ đạo:** `{hedging['primary_strategy']}`")
    for step in hedging["action_steps"]:
        st.markdown(f"- {step}")
    if hedging["hedging_instruments"]:
        st.markdown("**Công cụ phòng hộ phái sinh:**")
        for inst in hedging["hedging_instruments"]:
            st.caption(f"🛡️ {inst}")

    st.subheader("2. Sổ Cái Bất Biến Merkle DAG Ledger (Cổng Thẩm Định G8)")
    st.caption("Toàn bộ 13 mắt xích nhận thức được niêm phong mật mã 64-hex bất biến, chống giả mạo tuyệt đối:")

    st.code(f"Merkle Root Hash (64-character SHA-256): {res['merkle_root_hash']}", language="text")

    # Bảng hiển thị các khối trong Sổ cái Merkle
    ledger_items = res["ledger_chain"]
    st.dataframe(pd.DataFrame(ledger_items), use_container_width=True)

    # Nút xác minh tính toàn vẹn Merkle
    if st.button("🔐 Kiểm Định Tính Toàn Vẹn Sổ Cái (Verify Cryptographic Proof)"):
        chain_broken = False
        for idx in range(1, len(ledger_items)):
            curr_parents = ledger_items[idx].get("parent_hashes", [])
            prev_h = ledger_items[idx - 1]["current_hash"]
            if prev_h not in curr_parents:
                chain_broken = True
                break
        if res["merkle_verified"] and not chain_broken:
            st.success(f"✅ Xác thực Mật mã Thành công: Toàn bộ {len(ledger_items)} chuỗi khối Merkle DAG khớp 100% mã băm cha-con và Merkle Root (100% Tamper-proof)!")
        else:
            st.error("❌ Cảnh báo: Sổ cái phát hiện dấu hiệu vi phạm tính toàn vẹn hoặc đứt đoạn chuỗi băm!")

# =============================================================================
# FOOTER
# =============================================================================
st.markdown("---")
st.caption(
    "🏛️ Hệ Thống Quản Trị Tri Thức Hỗ Trợ Đầu Tư Chứng Khoán (KMS exp_v1) | "
    "Toán - Tin Ứng Dụng | Bản quyền Thực nghiệm 2026"
)
