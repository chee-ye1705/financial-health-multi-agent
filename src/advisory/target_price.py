# -*- coding: utf-8 -*-
"""
src/advisory/target_price.py - Thiết Lập Hành Lang Giá Mục Tiêu & Kịch Bản Phân Tầng
"""

from dataclasses import dataclass
from typing import Dict
from src.models.valuation_models import ValuationSummary

@dataclass
class TargetCorridor:
    bear_target: float          # Giá kịch bản tiêu cực (P10 Monte Carlo)
    base_target: float          # Giá kịch bản cơ sở (Blended Target)
    bull_target: float          # Giá kịch bản lạc quan (P90 Monte Carlo)
    current_price: float
    expected_return_base_pct: float
    risk_reward_ratio: float

class TargetPriceModeler:
    """Xây dựng hành lang giá kỳ vọng và tỷ lệ Rủi ro/Lợi nhuận (Risk-Reward)."""

    @staticmethod
    def build_corridor(valuation: ValuationSummary, stop_loss: float) -> TargetCorridor:
        curr = valuation.current_market_price
        base = valuation.blended_target_price
        bear = valuation.monte_carlo_p10
        bull = valuation.monte_carlo_p90

        exp_ret_base = ((base - curr) / curr) * 100 if curr > 0 else 0.0
        downside_risk = max(curr - stop_loss, 0.01)
        upside_potential = max(base - curr, 0.0)
        rr_ratio = upside_potential / downside_risk if downside_risk > 0 else 0.0

        return TargetCorridor(
            bear_target=round(bear, 2),
            base_target=round(base, 2),
            bull_target=round(bull, 2),
            current_price=round(curr, 2),
            expected_return_base_pct=round(exp_ret_base, 2),
            risk_reward_ratio=round(rr_ratio, 2)
        )
