# -*- coding: utf-8 -*-
"""
src/advisory/risk_hedging.py - Chiến Lược Quản Trị Rủi Ro & Phòng Hộ Danh Mục Đầu Tư
"""

from dataclasses import dataclass
from typing import List
from src.config import RecommendationType, FinancialHealthTier

@dataclass
class HedgingPlan:
    primary_strategy: str
    action_steps: List[str]
    stop_loss_trigger_price: float
    take_profit_target_1: float
    take_profit_target_2: float
    hedging_instruments: List[str]

class RiskHedgingAdvisor:
    """Đề xuất giải pháp phòng hộ rủi ro thị trường và quản trị drawdown."""

    @staticmethod
    def design_hedging_plan(
        rec: RecommendationType,
        tier: FinancialHealthTier,
        current_price: float,
        target_price: float,
        stop_loss: float,
        beta: float = 1.0
    ) -> HedgingPlan:
        tp1 = round(current_price + (target_price - current_price) * 0.5, 2)
        tp2 = round(target_price, 2)

        instruments = []
        steps = []

        if rec in [RecommendationType.STRONG_BUY, RecommendationType.BUY]:
            strategy = "Long Core Position with Dynamic Trailing Stop"
            steps.append("Mở vị thế mua theo phương pháp giải ngân nhiều đợt (30% - 40% - 30%).")
            steps.append(f"Kích hoạt lệnh dừng lỗ dứt khoát tại ngưỡng {stop_loss:,.1f} để bảo toàn vốn.")
            steps.append(f"Khi thị giá đạt mục tiêu 1 ({tp1:,.1f}), nâng điểm dừng lỗ lên mức giá vốn (Breakeven).")
            if beta > 1.2:
                instruments.append("Hợp đồng tương lai VN30F (Short Index Futures) phòng hộ biến động hệ thống khi thị trường chung đảo chiều.")
        elif rec == RecommendationType.HOLD:
            strategy = "Neutral Hold & Tight Range Monitoring"
            steps.append("Duy trì tỷ trọng hiện hữu, tạm hoãn giải ngân mới cho đến khi có tín hiệu bứt phá rõ nét.")
            steps.append(f"Giữ kỷ luật dừng lỗ nghiêm ngặt tại {stop_loss:,.1f}.")
        else:  # REDUCE or SELL
            strategy = "Capital Preservation & Active Liquidation"
            steps.append("Hạ tỷ trọng ngay trong các nhịp phục hồi kỹ thuật của thị trường.")
            steps.append("Chuyển dịch dòng tiền sang các tài sản phòng thủ (Tiền gửi, Trái phiếu CP, Cổ phiếu Tiêu dùng/Tiện ích cổ tức cao).")
            instruments.append("Nắm giữ tiền mặt (Cash is King) hoặc chứng chỉ tiền gửi ngắn hạn.")

        return HedgingPlan(
            primary_strategy=strategy,
            action_steps=steps,
            stop_loss_trigger_price=stop_loss,
            take_profit_target_1=tp1,
            take_profit_target_2=tp2,
            hedging_instruments=instruments
        )
