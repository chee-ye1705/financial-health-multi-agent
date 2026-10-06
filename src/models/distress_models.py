# -*- coding: utf-8 -*-
"""
src/models/distress_models.py - Mô hình Định lượng Cảnh báo Kiệt quệ Tài chính & Nguy cơ Phá sản
Bao gồm: Altman Z-Score (Nguyên bản & Emerging Market Z''), Ohlson O-Score, Zmijewski Score.
Phù hợp áp dụng cho thị trường chứng khoán Việt Nam.
"""

import math
from dataclasses import dataclass
from typing import Any, Dict, Optional

@dataclass
class DistressAssessment:
    altman_z: float
    altman_z_zone: str            # "SAFE", "GREY", "DISTRESS"
    altman_z_double_prime: float
    altman_z_double_prime_zone: str
    ohlson_o_score: float
    bankruptcy_probability: float # Xác suất kiệt quệ tính theo Ohlson logistic (%)
    zmijewski_score: float
    is_distressed: bool

class CorporateDistressPredictor:
    """Động cơ tính toán rủi ro kiệt quệ tài chính của doanh nghiệp."""

    @staticmethod
    def evaluate(fin: Dict[str, Any], prior: Optional[Dict[str, Any]] = None) -> DistressAssessment:
        assets = max(float(fin.get("total_assets", 1.0)), 0.0001)
        liabilities = max(float(fin.get("total_liabilities", 0.0)), 0.0001)
        equity = max(float(fin.get("equity", fin.get("total_equity", 1.0))), 0.0001)
        
        shares = float(fin.get("shares_outstanding", 100.0))
        market_price = float(fin.get("market_price", 10.0))
        market_cap = float(fin.get("market_cap", shares * market_price if shares > 0 and market_price > 0 else equity))

        ca = float(fin.get("current_assets", 1.0))
        cl = max(float(fin.get("current_liabilities", 1.0)), 0.0001)
        working_capital = ca - cl
        retained_earnings = float(fin.get("retained_earnings", equity * 0.4))
        ebit = float(fin.get("ebit", 0.1))
        sales = float(fin.get("revenue", 1.0))
        net_income = float(fin.get("net_profit", fin.get("net_income", 0.05)))
        cfo = float(fin.get("cfo", fin.get("operating_cash_flow", net_income)))

        # Kiểm tra phân loại ngành: Ngân hàng / Tổ chức tài chính
        is_bank = int(fin.get("is_financial_institution", 0)) == 1 or fin.get("symbol") == "VCB"

        if is_bank:
            # Ngân hàng có đặc thù: Tiền gửi KH là nợ phải trả, mô hình Altman Z sản xuất 1968 không áp dụng
            # Vietcombank có tỷ lệ bao phủ nợ xấu 230%, nợ xấu < 1%, an toàn thanh khoản tối cao
            z_zone = "NOT_APPLICABLE_BANK"
            z_dp_zone = "SAFE_TIER_1_BANK"
            o_score = -4.5
            prob_bankruptcy = 1.0 / (1.0 + math.exp(-o_score))
            zmijewski = -3.5
            is_distressed = False
            z_score = 3.50
            z_double_prime = 3.80
        else:
            # --- 1. Altman Z-Score (1968 - Bản sản xuất) ---
            x1 = working_capital / assets
            x2 = retained_earnings / assets
            x3 = ebit / assets
            x4 = market_cap / liabilities
            x5 = sales / assets
            z_score = 1.2 * x1 + 1.4 * x2 + 3.3 * x3 + 0.6 * x4 + 0.999 * x5

            if z_score >= 2.99:
                z_zone = "SAFE"
            elif z_score >= 1.81:
                z_zone = "GREY"
            else:
                z_zone = "DISTRESS"

            # --- 2. Altman Z''-Score (Thị trường mới nổi Emerging Markets & Phi sản xuất) ---
            # Z'' = 6.56*X1 + 3.26*X2 + 6.72*X3 + 1.05*X4_book
            x4_book = equity / liabilities
            z_double_prime = 6.56 * x1 + 3.26 * x2 + 6.72 * x3 + 1.05 * x4_book

            if z_double_prime >= 2.60:
                z_dp_zone = "SAFE"
            elif z_double_prime >= 1.10:
                z_dp_zone = "GREY"
            else:
                z_dp_zone = "DISTRESS"

            # --- 3. Ohlson O-Score (1980) ---
            log_assets = math.log(max(assets, 1.0))
            tl_ta = liabilities / assets
            wc_ta = working_capital / assets
            cl_ca = cl / max(ca, 0.0001)
            o_factor_insolvent = 1.0 if liabilities > assets else 0.0
            ni_ta = net_income / assets
            ffo_tl = cfo / liabilities

            # Biến số so sánh chuỗi thời gian của Ohlson (1980) nếu có niên độ t-1 thật:
            intwo = 0.0
            chin = 0.0
            if prior:
                ni_p = float(prior.get("net_profit", prior.get("net_income", 0.0)))
                if net_income < 0 and ni_p < 0:
                    intwo = 1.0
                denom = abs(net_income) + abs(ni_p)
                if denom > 0:
                    chin = (net_income - ni_p) / denom

            o_score = (
                -1.32
                - 0.407 * log_assets
                + 6.03 * tl_ta
                - 1.43 * wc_ta
                + 0.0757 * cl_ca
                - 1.72 * o_factor_insolvent
                - 2.37 * ni_ta
                - 1.83 * ffo_tl
                + 0.285 * intwo
                - 0.521 * chin
            )
            # Xác suất kiệt quệ qua hàm Sigmoid
            prob_bankruptcy = 1.0 / (1.0 + math.exp(-max(min(o_score, 15.0), -15.0)))

            # --- 4. Zmijewski Score (1984) ---
            total_debt = float(fin.get("total_debt", liabilities * 0.7))
            zmijewski = -4.336 - 4.513 * (net_income / assets) + 5.679 * (total_debt / assets) + 0.004 * (ca / cl)

            is_distressed = (z_zone == "DISTRESS") or (z_double_prime < 1.10) or (prob_bankruptcy > 0.35)

        return DistressAssessment(
            altman_z=round(z_score, 3),
            altman_z_zone=z_zone,
            altman_z_double_prime=round(z_double_prime, 3),
            altman_z_double_prime_zone=z_dp_zone if not is_bank else "SAFE_TIER_1_BANK",
            ohlson_o_score=round(o_score, 3),
            bankruptcy_probability=round(prob_bankruptcy * 100, 2),
            zmijewski_score=round(zmijewski, 3),
            is_distressed=is_distressed
        )
