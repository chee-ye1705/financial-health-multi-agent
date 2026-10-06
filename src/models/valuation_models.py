# -*- coding: utf-8 -*-
"""
src/models/valuation_models.py - Mô hình Định giá Doanh nghiệp Nội tại Đa tầng
Bao gồm:
1. Chiết khấu dòng tiền tự do doanh nghiệp (DCF 2 giai đoạn)
2. Thặng dư thu nhập (Residual Income Model - RIM)
3. Định giá tương đối Bội số P/E & P/B
4. Giá mục tiêu tổng hợp (Blended Target Price)
5. Lượng hóa Biên an toàn (Margin of Safety - Benjamin Graham)
6. Mô phỏng Monte Carlo (5000 kịch bản ngẫu nhiên WACC và g)
"""

import math
import numpy as np
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple
from src.config import DEFAULT_CONFIG, ValuationAssumptions

@dataclass
class ValuationSummary:
    dcf_intrinsic_value: float          # Giá trị nội tại mỗi cổ phần theo DCF (nghìn VNĐ)
    residual_income_value: float        # Giá trị theo mô hình thặng dư thu nhập (RIM)
    pe_relative_value: float            # Giá trị theo bội số P/E
    pb_relative_value: float            # Giá trị theo bội số P/B
    blended_target_price: float         # Giá mục tiêu tổng hợp có trọng số
    current_market_price: float         # Thị giá hiện tại trên sàn
    margin_of_safety: float             # Biên an toàn = (Target - Price) / Price (%)
    wacc: float                         # Chi phí sử dụng vốn bình quân
    monte_carlo_p10: float              # Phân vị 10% (Kịch bản xấu nhất)
    monte_carlo_p50: float              # Phân vị 50% (Kịch bản cơ sở)
    monte_carlo_p90: float              # Phân vị 90% (Kịch bản lạc quan)

class IntrinsicValuationEngine:
    """Động cơ tính toán định giá nội tại và lượng hóa biên an toàn đầu tư."""

    def __init__(self, assumptions: ValuationAssumptions = DEFAULT_CONFIG.valuation):
        self.cfg = assumptions

    def compute_wacc(
        self,
        market_cap: float,
        total_debt: float,
        beta: float = 1.0,
        cost_of_debt_pretax: float = 0.075
    ) -> float:
        """Tính WACC dựa trên CAPM và chi phí nợ sau thuế."""
        rf = self.cfg.risk_free_rate
        erp = self.cfg.equity_risk_premium
        tax = self.cfg.corporate_tax_rate

        # Chi phí vốn chủ Ke = Rf + Beta * ERP
        ke = rf + beta * erp
        kd_after_tax = cost_of_debt_pretax * (1.0 - tax)

        total_capital = max(market_cap + total_debt, 0.0001)
        we = market_cap / total_capital
        wd = total_debt / total_capital

        wacc = we * ke + wd * kd_after_tax
        return max(wacc, 0.06)  # Sàn WACC tối thiểu 6%

    def evaluate(
        self,
        fin: Dict[str, Any],
        market_price: float = None,
        beta: float = None,
        projected_growth_rates: List[float] = None
    ) -> ValuationSummary:
        shares = max(float(fin.get("shares_outstanding", 100.0)), 1.0)
        net_income = float(fin.get("net_profit", fin.get("net_income", 10.0)))
        equity = max(float(fin.get("equity", fin.get("total_equity", 50.0))), 1.0)
        debt = float(fin.get("total_debt", 30.0))
        cash = float(fin.get("cash_and_equivalents", 10.0))

        if market_price is None or market_price <= 0:
            market_price = float(fin.get("market_price", 25.0))
        if beta is None or beta <= 0:
            beta = float(fin.get("beta", 1.0))

        market_cap = market_price * shares

        # Tính WACC
        wacc = self.compute_wacc(market_cap, debt, beta=beta)

        # 1. Dòng tiền tự do ban đầu (FCFF0)
        ebit = float(fin.get("ebit", net_income * 1.25))
        tax = self.cfg.corporate_tax_rate
        nopat = ebit * (1.0 - tax)
        depreciation = float(fin.get("depreciation", net_income * 0.25))
        capex = float(fin.get("capex", fin.get("capital_expenditures", depreciation * 1.1)))
        delta_wc = max(net_income * 0.05, 0.0)

        fcff_0 = nopat + depreciation - capex - delta_wc
        if fcff_0 <= 0:
            cfo = float(fin.get("cfo", fin.get("operating_cash_flow", 5.0)))
            fcff_0 = max(cfo - capex, net_income * 0.5, 1.0)

        # 2. DCF 2 giai đoạn (5 năm tăng trưởng cao + vĩnh viễn)
        growth_rates = projected_growth_rates or [0.10, 0.09, 0.08, 0.07, 0.06]
        pv_fcff = 0.0
        current_fcff = fcff_0

        for i, g in enumerate(growth_rates, 1):
            current_fcff *= (1.0 + g)
            pv_fcff += current_fcff / ((1.0 + wacc) ** i)

        # Terminal Value (Gordon Growth)
        g_terminal = min(self.cfg.terminal_growth_rate, wacc - 0.015)
        terminal_fcff = current_fcff * (1.0 + g_terminal)
        terminal_value = terminal_fcff / (wacc - g_terminal)
        pv_terminal_value = terminal_value / ((1.0 + wacc) ** len(growth_rates))

        enterprise_value = pv_fcff + pv_terminal_value
        equity_value_dcf = max(enterprise_value + cash - debt, 0.5 * market_cap)
        dcf_per_share = equity_value_dcf / shares

        # 3. Residual Income Model (RIM)
        ke = self.cfg.risk_free_rate + beta * self.cfg.equity_risk_premium
        book_value_per_share = equity / shares
        roe = net_income / equity
        abnormal_earnings = (roe - ke) * book_value_per_share
        pv_ri = sum(abnormal_earnings * (1.04 ** t) / ((1.0 + ke) ** t) for t in range(1, 6))
        terminal_ri = (abnormal_earnings * (1.04 ** 5) * 1.02) / max(ke - 0.02, 0.03)
        pv_terminal_ri = terminal_ri / ((1.0 + ke) ** 5)
        rim_per_share = max(book_value_per_share + pv_ri + pv_terminal_ri, 0.5 * book_value_per_share)

        # 4. Relative Valuation (P/E & P/B)
        eps = max(net_income / shares, 0.1)
        # Bội số định giá hợp lý theo ngành
        is_bank = int(fin.get("is_financial_institution", 0)) == 1 or fin.get("symbol") == "VCB"
        industry_pe = 13.5 if is_bank else 15.0
        industry_pb = 2.2 if is_bank else 1.8

        pe_value = max(eps * industry_pe, 1.0)
        pb_value = max(book_value_per_share * industry_pb, 1.0)

        # 5. Giá mục tiêu tổng hợp (Blended Target Price)
        # Trọng số: DCF 40%, RIM 25%, P/E 20%, P/B 15%
        blended_target = (
            0.40 * dcf_per_share
            + 0.25 * rim_per_share
            + 0.20 * pe_value
            + 0.15 * pb_value
        )
        margin_of_safety = (blended_target - market_price) / max(market_price, 0.001)

        # 6. Monte Carlo Simulations (5000 kịch bản)
        np.random.seed(42)
        sim_wacc = np.random.normal(wacc, 0.01, self.cfg.monte_carlo_simulations)
        sim_g = np.random.normal(g_terminal, 0.004, self.cfg.monte_carlo_simulations)
        sim_prices = []

        for sw, sg in zip(sim_wacc, sim_g):
            if sw > sg + 0.01:
                tv = (current_fcff * (1.0 + sg)) / (sw - sg)
                ev = pv_fcff + tv / ((1.0 + sw) ** len(growth_rates))
                eq_v = max(ev + cash - debt, 0.0)
                sim_prices.append(eq_v / shares)

        if sim_prices:
            p10 = float(np.percentile(sim_prices, 10))
            p50 = float(np.percentile(sim_prices, 50))
            p90 = float(np.percentile(sim_prices, 90))
        else:
            p10, p50, p90 = dcf_per_share * 0.8, dcf_per_share, dcf_per_share * 1.25

        return ValuationSummary(
            dcf_intrinsic_value=round(dcf_per_share, 2),
            residual_income_value=round(rim_per_share, 2),
            pe_relative_value=round(pe_value, 2),
            pb_relative_value=round(pb_value, 2),
            blended_target_price=round(blended_target, 2),
            current_market_price=round(market_price, 2),
            margin_of_safety=round(margin_of_safety, 4),
            wacc=round(wacc, 4),
            monte_carlo_p10=round(p10, 2),
            monte_carlo_p50=round(p50, 2),
            monte_carlo_p90=round(p90, 2)
        )
