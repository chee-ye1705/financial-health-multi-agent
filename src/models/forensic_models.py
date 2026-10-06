# -*- coding: utf-8 -*-
"""
src/models/forensic_models.py - Mô hình Kế toán Pháp y & Đánh giá Chất lượng Lợi nhuận
Bao hàm:
1. Piotroski F-Score (9 tiêu chí sức khỏe tài chính cơ bản)
2. Beneish M-Score (8 chỉ số phát hiện hành vi thao túng & gian lận BCTC)
3. Tỷ lệ dồn tích Sloan Accrual

ĐẶC BIỆT (Khắc phục lỗi của Thầy):
- Truyền số liệu năm trước t-1 THẬT từ SQLite vào `prior`, LOẠI BỎ HOÀN TOÀN hệ số nhân giả lập 0.95.
- Nếu không có năm trước (niên độ đầu tiên), đánh dấu rõ ràng `is_prior_available = False`
  và dùng chuẩn trung tính thay vì ngụy tạo số liệu.
"""

from dataclasses import dataclass
from typing import Any, Dict, Optional

@dataclass
class ForensicReport:
    piotroski_f_score: int              # Điểm 0 - 9
    piotroski_tier: str                 # "HIGH_QUALITY" (8-9), "MODERATE" (5-7), "WEAK" (0-4)
    piotroski_signals: Dict[str, int]   # Từng tín hiệu thành phần 0 hoặc 1

    beneish_m_score: float              # Điểm M-Score
    beneish_indices: Dict[str, float]   # 8 chỉ số DSRI, GMI, AQI, SGI, DEPI, SGAI, LVGI, TATA
    is_manipulator_likely: bool         # Cảnh báo bóp méo BCTC (M-Score > -1.78)
    sloan_accrual_ratio: float          # Tỷ lệ dồn tích Sloan Accrual
    is_prior_real: bool                 # Xác nhận sử dụng dữ liệu năm t-1 thật từ CSDL

class ForensicAccountingScanner:
    """Động cơ rà quét pháp y kế toán và chất lượng lợi nhuận theo chuẩn quốc tế."""

    @staticmethod
    def evaluate(current: Dict[str, Any], prior: Optional[Dict[str, Any]] = None) -> ForensicReport:
        is_prior_real = prior is not None and bool(prior)

        # Dữ liệu năm hiện tại t
        ni_t = float(current.get("net_profit", current.get("net_income", 1.0)))
        assets_t = max(float(current.get("total_assets", 1.0)), 0.0001)
        cfo_t = float(current.get("cfo", current.get("operating_cash_flow", ni_t * 1.1)))
        ca_t = float(current.get("current_assets", 1.0))
        cl_t = max(float(current.get("current_liabilities", 1.0)), 0.0001)
        cr_t = ca_t / cl_t
        shares_t = float(current.get("shares_outstanding", 100.0))
        rev_t = max(float(current.get("revenue", 1.0)), 0.0001)
        cogs_t = float(current.get("cogs", rev_t * 0.7))
        gross_profit_t = float(current.get("gross_profit", rev_t - cogs_t))
        gm_t = gross_profit_t / rev_t
        aturn_t = rev_t / assets_t
        ltd_t = float(current.get("long_term_debt", 0.0))
        ar_t = float(current.get("accounts_receivable", rev_t * 0.15))
        inventory_t = float(current.get("inventory", 0.0))
        ppe_t = float(current.get("property_plant_equipment", max(assets_t - ca_t, 0.0)))
        dep_t = float(current.get("depreciation", ppe_t * 0.08))
        sga_t = float(current.get("operating_expense", rev_t * 0.10))
        tot_debt_t = float(current.get("total_debt", current.get("total_liabilities", assets_t * 0.5)))
        
        roa_t = ni_t / assets_t

        f_signals: Dict[str, int] = {}

        # =========================================================================
        # 1. PIOTROSKI F-SCORE (9 Tín hiệu)
        # =========================================================================
        # Nhóm 1: Khả năng sinh lời (Profitability)
        f_signals["ROA_positive"] = 1 if roa_t > 0 else 0
        f_signals["CFO_positive"] = 1 if cfo_t > 0 else 0
        f_signals["Accrual_quality"] = 1 if (cfo_t / assets_t) > roa_t else 0

        if is_prior_real:
            # Dữ liệu năm trước t-1 THỰC TẾ từ CSDL (KHÔNG dùng 0.95!)
            ni_p = float(prior.get("net_profit", prior.get("net_income", 0.0)))
            assets_p = max(float(prior.get("total_assets", 1.0)), 0.0001)
            cfo_p = float(prior.get("cfo", prior.get("operating_cash_flow", ni_p)))
            ca_p = float(prior.get("current_assets", 1.0))
            cl_p = max(float(prior.get("current_liabilities", 1.0)), 0.0001)
            cr_p = ca_p / cl_p
            shares_p = float(prior.get("shares_outstanding", shares_t))
            rev_p = max(float(prior.get("revenue", 1.0)), 0.0001)
            cogs_p = float(prior.get("cogs", rev_p * 0.7))
            gross_profit_p = float(prior.get("gross_profit", rev_p - cogs_p))
            gm_p = gross_profit_p / rev_p
            aturn_p = rev_p / assets_p
            ltd_p = float(prior.get("long_term_debt", 0.0))
            ar_p = max(float(prior.get("accounts_receivable", rev_p * 0.15)), 0.0001)
            ppe_p = max(float(prior.get("property_plant_equipment", max(assets_p - ca_p, 0.0))), 0.0001)
            dep_p = max(float(prior.get("depreciation", ppe_p * 0.08)), 0.0001)
            sga_p = max(float(prior.get("operating_expense", rev_p * 0.10)), 0.0001)
            tot_debt_p = max(float(prior.get("total_debt", prior.get("total_liabilities", assets_p * 0.5))), 0.0001)

            roa_p = ni_p / assets_p

            f_signals["delta_ROA"] = 1 if roa_t > roa_p else 0
            f_signals["delta_Leverage"] = 1 if (ltd_t / assets_t) <= (ltd_p / assets_p) else 0
            f_signals["delta_Liquidity"] = 1 if cr_t > cr_p else 0
            f_signals["No_Dilution"] = 1 if shares_t <= shares_p else 0
            f_signals["delta_GrossMargin"] = 1 if gm_t > gm_p else 0
            f_signals["delta_AssetTurnover"] = 1 if aturn_t > aturn_p else 0

            # 2. BENEISH M-SCORE CHUẨN (8 Chỉ số với năm t-1 thực)
            # Days Sales in Receivables Index (DSRI)
            dsri = ((ar_t / rev_t) / (ar_p / rev_p)) if (rev_p > 0 and ar_p > 0) else 1.0
            # Gross Margin Index (GMI)
            gmi = (gm_p / gm_t) if gm_t > 0 else 1.0
            # Asset Quality Index (AQI)
            non_ca_t = assets_t - (ca_t + ppe_t)
            non_ca_p = assets_p - (ca_p + ppe_p)
            aqi_t = non_ca_t / assets_t
            aqi_p = non_ca_p / assets_p
            aqi = (aqi_t / aqi_p) if (aqi_p > 0 and aqi_t > 0) else 1.0
            # Sales Growth Index (SGI)
            sgi = rev_t / rev_p if rev_p > 0 else 1.0
            # Depreciation Index (DEPI)
            dep_rate_t = dep_t / (ppe_t + dep_t) if (ppe_t + dep_t) > 0 else 0.08
            dep_rate_p = dep_p / (ppe_p + dep_p) if (ppe_p + dep_p) > 0 else 0.08
            depi = (dep_rate_p / dep_rate_t) if dep_rate_t > 0 else 1.0
            # Sales General and Administrative expenses Index (SGAI)
            sgai = ((sga_t / rev_t) / (sga_p / rev_p)) if (rev_p > 0 and sga_p > 0) else 1.0
            # Leverage Index (LVGI)
            lvgi = ((tot_debt_t / assets_t) / (tot_debt_p / assets_p)) if assets_p > 0 else 1.0

            avg_assets = (assets_t + assets_p) / 2.0

        else:
            # Niên độ đầu tiên không có kỳ trước -> Thiết lập trung tính, KHÔNG tạo số giả!
            f_signals["delta_ROA"] = 1 if roa_t > 0.08 else 0
            f_signals["delta_Leverage"] = 1 if (ltd_t / assets_t) <= 0.30 else 0
            f_signals["delta_Liquidity"] = 1 if cr_t >= 1.2 else 0
            f_signals["No_Dilution"] = 1
            f_signals["delta_GrossMargin"] = 1 if gm_t >= 0.20 else 0
            f_signals["delta_AssetTurnover"] = 1 if aturn_t >= 0.70 else 0

            dsri = 1.0
            gmi = 1.0
            aqi = 1.0
            sgi = 1.0
            depi = 1.0
            sgai = 1.0
            lvgi = 1.0
            avg_assets = assets_t

        total_f_score = sum(f_signals.values())
        if total_f_score >= 8:
            f_tier = "HIGH_QUALITY"
        elif total_f_score >= 5:
            f_tier = "MODERATE"
        else:
            f_tier = "WEAK"

        # Total Accruals to Total Assets (TATA)
        total_accruals = ni_t - cfo_t
        tata = total_accruals / assets_t

        # Sloan Accrual Ratio = (Net Income - CFO) / Average Total Assets
        sloan_accrual = total_accruals / avg_assets if avg_assets > 0 else 0.0

        # Phương trình Beneish M-Score chuẩn:
        # M = -4.84 + 0.920*DSRI + 0.528*GMI + 0.404*AQI + 0.892*SGI + 0.115*DEPI - 0.172*SGAI + 4.037*TATA + 0.0327*LVGI
        if is_prior_real:
            beneish_m = (
                -4.84
                + 0.920 * dsri
                + 0.528 * gmi
                + 0.404 * aqi
                + 0.892 * sgi
                + 0.115 * depi
                - 0.172 * sgai
                + 4.037 * tata
                + 0.0327 * lvgi
            )
            is_manipulator = beneish_m > -1.78
        else:
            # Không có niên độ t-1 để so sánh động -> Thiết lập điểm M trung tính an toàn (-2.22),
            # tuyệt đối không kết luận gian lận khi thiếu dữ liệu so sánh cơ sở
            beneish_m = -2.22
            is_manipulator = False

        beneish_dict = {
            "DSRI": round(dsri, 3),
            "GMI": round(gmi, 3),
            "AQI": round(aqi, 3),
            "SGI": round(sgi, 3),
            "DEPI": round(depi, 3),
            "SGAI": round(sgai, 3),
            "LVGI": round(lvgi, 3),
            "TATA": round(tata, 4)
        }

        return ForensicReport(
            piotroski_f_score=total_f_score,
            piotroski_tier=f_tier,
            piotroski_signals=f_signals,
            beneish_m_score=round(beneish_m, 3),
            beneish_indices=beneish_dict,
            is_manipulator_likely=is_manipulator,
            sloan_accrual_ratio=round(sloan_accrual, 4),
            is_prior_real=is_prior_real
        )
