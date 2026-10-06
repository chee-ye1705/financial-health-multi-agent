# -*- coding: utf-8 -*-
"""
src/advisory/recommendation.py - Bộ Tổng Hợp Khuyến Nghị Đầu Tư & Báo Cáo Tư Vấn Chuyên Sâu
"""

from dataclasses import dataclass
from typing import Any, Dict, List
from src.config import RecommendationType, FinancialHealthTier

@dataclass
class ExecutiveAdvisoryReport:
    ticker: str
    company_name: str
    recommendation: RecommendationType
    health_tier: FinancialHealthTier
    composite_health_score: float
    current_price: float
    target_price: float
    margin_of_safety_pct: float
    stop_loss_price: float
    investment_time_horizon: str        # "Dài hạn (1-3 năm)", "Trung hạn (6-12 tháng)", "Tránh đầu tư"
    portfolio_allocation_weight_pct: float
    executive_summary: str
    key_strengths: List[str]
    critical_risks: List[str]
    scenario_outlook: Dict[str, float]

class InvestmentAdvisorySynthesizer:
    """Bộ tạo báo cáo khuyến nghị đầu tư chiến lược chuẩn mực quốc tế."""

    @staticmethod
    def generate_report(
        ticker: str,
        company_name: str,
        judgment: Any,
        valuation: Any,
        ratios: Any,
        allocation_weight: float = 5.0
    ) -> ExecutiveAdvisoryReport:
        rec = judgment.recommended_action
        tier = judgment.health_tier
        curr_p = valuation.current_market_price
        target_p = valuation.blended_target_price
        mos_pct = valuation.margin_of_safety * 100

        # Xác định giá dừng lỗ Stop-Loss động (Dynamic Stop-Loss Corridor)
        if rec in [RecommendationType.STRONG_BUY, RecommendationType.BUY]:
            stop_loss = round(curr_p * 0.92, 2)  # Dừng lỗ 8%
            horizon = "Trung và Dài hạn (1 - 3 năm)"
        elif rec == RecommendationType.HOLD:
            stop_loss = round(curr_p * 0.90, 2)  # Dừng lỗ 10%
            horizon = "Theo dõi ngắn hạn (3 - 6 tháng)"
            allocation_weight = min(allocation_weight, 5.0)
        else:  # REDUCE or SELL
            stop_loss = round(curr_p * 0.98, 2)
            horizon = "Khuyến nghị hạ tỷ trọng / Thoát vị thế / Không mua mới"
            allocation_weight = 0.0

        strengths = []
        if ratios.roe >= 0.15:
            strengths.append(f"Khả năng sinh lời cao: ROE đạt {ratios.roe*100:.1f}%, ROIC đạt {ratios.roic*100:.1f}%.")
        if ratios.free_cash_flow > 0:
            strengths.append(f"Dòng tiền tự do FCF dương vững mạnh ({ratios.free_cash_flow:,.0f} tỷ VNĐ).")
        if valuation.margin_of_safety >= 0.15:
            strengths.append(f"Biên an toàn định giá chiết khấu hấp dẫn ({mos_pct:.1f}%).")
        if ratios.interest_coverage_ratio >= 4.0:
            strengths.append(f"Khả năng thanh toán chi phí nợ vững chắc (ICR = {ratios.interest_coverage_ratio:.1f}x).")

        risks = judgment.key_debates if hasattr(judgment, "key_debates") else []

        summary = (
            f"BÁO CÁO TƯ VẤN ĐẦU TƯ CỔ PHIẾU [{ticker} - {company_name}]:\n"
            f"- Xếp hạng Sức khỏe Tài chính: {tier.value if hasattr(tier, 'value') else str(tier)} ({judgment.composite_health_score}/10 điểm).\n"
            f"- Khuyến nghị Hành động: {rec.value if hasattr(rec, 'value') else str(rec)}.\n"
            f"- Thị giá hiện tại: {curr_p:,.1f} | Giá mục tiêu định giá: {target_p:,.1f} (Biên an toàn: {mos_pct:+.1f}%).\n"
            f"- Ngưỡng cắt lỗ bảo vệ danh mục: {stop_loss:,.1f}.\n"
            f"- Tỷ trọng danh mục khuyến nghị: {allocation_weight:.1f}%.\n"
            f"- Phán quyết Trọng tài: {judgment.court_verdict}"
        )

        return ExecutiveAdvisoryReport(
            ticker=ticker,
            company_name=company_name,
            recommendation=rec,
            health_tier=tier,
            composite_health_score=judgment.composite_health_score,
            current_price=curr_p,
            target_price=target_p,
            margin_of_safety_pct=round(mos_pct, 2),
            stop_loss_price=stop_loss,
            investment_time_horizon=horizon,
            portfolio_allocation_weight_pct=allocation_weight,
            executive_summary=summary,
            key_strengths=strengths,
            critical_risks=risks,
            scenario_outlook=judgment.scenario_probabilities
        )
