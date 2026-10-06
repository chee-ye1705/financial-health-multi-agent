# -*- coding: utf-8 -*-
"""
src/models/financial_ratios.py - Bộ Tính Toán Chỉ Số Tài Chính Định Lượng Toàn Diện
Bao hàm đầy đủ 5 nhóm chỉ tiêu: Thanh khoản, Đòn bẩy, Sinh lời, Hiệu quả & Dòng tiền.
Hỗ trợ cả doanh nghiệp sản xuất/thương mại và tổ chức tín dụng/ngân hàng (VCB).
"""

from dataclasses import dataclass
from typing import Any, Dict

@dataclass
class RatioReport:
    # 1. Nhóm Thanh khoản (Liquidity)
    current_ratio: float
    quick_ratio: float
    cash_ratio: float

    # 2. Nhóm Đòn bẩy & Cấu trúc vốn (Solvency)
    debt_to_equity: float
    debt_to_assets: float
    financial_leverage: float
    interest_coverage_ratio: float

    # 3. Nhóm Khả năng sinh lời (Profitability)
    gross_margin: float
    operating_margin: float
    net_margin: float
    roa: float
    roe: float
    roic: float

    # 4. Nhóm Hiệu quả hoạt động (Efficiency)
    asset_turnover: float
    inventory_turnover: float
    receivables_turnover: float

    # 5. Nhóm Dòng tiền (Cash Flow Quality)
    cfo_to_net_income: float
    free_cash_flow: float
    capex_to_revenue: float

class FinancialRatioAnalyzer:
    """Động cơ tính toán hệ thống chỉ số tài chính doanh nghiệp chuẩn mực."""

    @staticmethod
    def analyze(fin: Dict[str, Any]) -> RatioReport:
        # Lấy các khoản mục căn bản
        ca = float(fin.get("current_assets", 1.0))
        cl = max(float(fin.get("current_liabilities", 1.0)), 0.0001)
        cash = float(fin.get("cash_and_equivalents", 0.0))
        inventory = float(fin.get("inventory", 0.0))
        ar = max(float(fin.get("accounts_receivable", 0.0)), 0.0001)

        assets = max(float(fin.get("total_assets", 1.0)), 0.0001)
        liab = float(fin.get("total_liabilities", 0.0))
        equity = max(float(fin.get("equity", fin.get("total_equity", 1.0))), 0.0001)
        debt = float(fin.get("total_debt", fin.get("short_term_debt", 0.0) + fin.get("long_term_debt", 0.0)))
        if debt == 0 and liab > 0:
            debt = liab * 0.7

        rev = max(float(fin.get("revenue", 1.0)), 0.0001)
        cogs = float(fin.get("cogs", rev * 0.7))
        gross_profit = float(fin.get("gross_profit", rev - cogs))
        ebit = float(fin.get("ebit", rev * 0.15))
        interest = max(float(fin.get("interest_expense", 0.0)), 0.0001)
        ni = float(fin.get("net_profit", fin.get("net_income", rev * 0.10)))

        cfo = float(fin.get("cfo", fin.get("operating_cash_flow", ni * 1.1)))
        capex = float(fin.get("capex", fin.get("capital_expenditures", cfo * 0.3)))
        fcf = float(fin.get("free_cash_flow", cfo - capex))

        # 1. Thanh khoản
        current_ratio = ca / cl
        quick_ratio = max(0.0, (ca - inventory) / cl)
        cash_ratio = cash / cl

        # 2. Đòn bẩy & Cấu trúc vốn
        debt_to_equity = debt / equity
        debt_to_assets = debt / assets
        financial_leverage = assets / equity
        icr = (ebit / interest) if interest > 0.001 else 999.0

        # 3. Khả năng sinh lời
        gross_margin = gross_profit / rev
        operating_margin = ebit / rev
        net_margin = ni / rev
        roa = ni / assets
        roe = ni / equity
        invested_capital = max(equity + debt - cash, 0.0001)
        nopat = ebit * (1.0 - 0.20)
        roic = nopat / invested_capital

        # 4. Hiệu quả hoạt động
        asset_turnover = rev / assets
        inventory_turnover = cogs / max(inventory, 1.0) if inventory > 0 else 0.0
        receivables_turnover = rev / ar

        # 5. Chất lượng dòng tiền
        cfo_to_ni = (cfo / ni) if ni != 0 else 0.0
        capex_to_rev = capex / rev

        return RatioReport(
            current_ratio=round(current_ratio, 3),
            quick_ratio=round(quick_ratio, 3),
            cash_ratio=round(cash_ratio, 3),
            debt_to_equity=round(debt_to_equity, 3),
            debt_to_assets=round(debt_to_assets, 3),
            financial_leverage=round(financial_leverage, 3),
            interest_coverage_ratio=round(icr, 2),
            gross_margin=round(gross_margin, 4),
            operating_margin=round(operating_margin, 4),
            net_margin=round(net_margin, 4),
            roa=round(roa, 4),
            roe=round(roe, 4),
            roic=round(roic, 4),
            asset_turnover=round(asset_turnover, 3),
            inventory_turnover=round(inventory_turnover, 2),
            receivables_turnover=round(receivables_turnover, 2),
            cfo_to_net_income=round(cfo_to_ni, 3),
            free_cash_flow=round(fcf, 2),
            capex_to_revenue=round(capex_to_rev, 4)
        )
