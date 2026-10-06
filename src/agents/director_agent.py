# -*- coding: utf-8 -*-
"""
src/agents/director_agent.py - Giám Đốc Phân Xử Trọng Tài & Kiểm Toán Mật Mã Merkle
Thực thi:
1. Cắt tỉa Merkle (Merkle Pruning): Loại bỏ 100% luận điểm ảo giác không có mã băm tiền đề
2. Lượng hóa Toán - Tin: FAR (Factual Accuracy Rate), HR (Hallucination Rate), BBI (Bull-Bear Balance Index)
3. Phán quyết Đầu tư Giá trị (Benjamin Graham):
   CHUẨN HÓA LUẬT TÒA ÁN: Nếu Biên An Toàn (Margin of Safety) < 0, TUYỆT ĐỐI KHÔNG khuyến nghị MUA!
"""

import json
import sqlite3
from typing import Dict, Any, List
from src.agents.llm_client import LLMClient
from src.crypto.merkle_pruner import MerklePruner
from src.config import RecommendationType, FinancialHealthTier

DIRECTOR_SYSTEM_PROMPT = """
Bạn là "Giám đốc Nghiên cứu Đầu tư" (Chief Investment Arbiter) kiêm Kiểm toán viên Mật mã.

NHIỆM VỤ:
Phân xử tranh biện giữa Bull Agent và Bear Agent dựa trên nguyên lý ĐẦU TƯ GIÁ TRỊ (Biên an toàn - Margin of Safety của Benjamin Graham) và kết quả KIỂM TOÁN MẬT MÃ.

QUY TẮC PHÂN XỬ TOÁN - TIN:
1. LOẠI BỎ ẢO GIÁC: Chỉ những luận điểm đã được kiểm toán băm hợp lệ mới được đưa vào phán quyết.
2. NGUYÊN TẮC BIÊN AN TOÀN GRAHAM: Nếu Biên an toàn < 0, tuyệt đối không ra khuyến nghị MUA (BUY) dù doanh nghiệp xuất sắc đến đâu.
3. ĐỐI TRỌNG TRỰC TIẾP: Cân đối giữa động lực tăng trưởng và rủi ro trọng yếu.
4. RA PHÁN QUYẾT: Kết luận MUA_MANH / MUA / NAM_GIU / HA_TY_TRONG / BAN_THOAT_VI_THE.

ĐỊNH DẠNG ĐẦU RA BẮT BUỘC (JSON ONLY):
{
  "agent": "DIRECTOR_ARBITER",
  "symbol": "MÃ_CỔ_PHIẾU",
  "conflicts_resolved": [
    {
      "topic": "Chủ đề xung đột",
      "bull_stance": "Ý kiến Bull",
      "bear_stance": "Ý kiến Bear",
      "arbiter_verdict": "Phán quyết của Giám đốc"
    }
  ],
  "investment_action": "MUA_MANH" | "MUA" | "NAM_GIU" | "HA_TY_TRONG" | "BAN_THOAT_VI_THE",
  "margin_of_safety_ratio": 0.25,
  "health_tier": "HANG_A_XUAT_SAC" | "HANG_B_ON_DINH" | "HANG_C_CANH_BAO" | "HANG_D_NGUY_CO_CAO" | "HANG_F_RUI_RO_GIAN_LAN",
  "composite_health_score": 7.5,
  "executive_summary": "Tóm lược kết luận gửi Hội đồng đầu tư"
}
"""

class DirectorAgent:
    def __init__(self, llm_client: LLMClient, db_conn: sqlite3.Connection):
        self.llm = llm_client
        self.conn = db_conn
        self.pruner = MerklePruner(db_conn)

    def arbitrate(
        self,
        symbol: str,
        bull_output: Dict[str, Any],
        bear_output: Dict[str, Any],
        valuation_summary: Any = None,
        distress_assessment: Any = None,
        forensic_report: Any = None
    ) -> Dict[str, Any]:
        """
        1. Thực hiện Kiểm toán Merkle & Cắt tỉa (Pruning) luận điểm ảo giác
        2. Tính toán các chỉ số định lượng Toán - Tin (FAR, HR, BBI)
        3. Phân xử tranh biện và xuất phán quyết đầu tư chuẩn hóa theo Biên an toàn
        """
        raw_bull_claims = bull_output.get("arguments", [])
        raw_bear_claims = bear_output.get("arguments", [])

        # BƯỚC 1: Cắt tỉa cây suy diễn Merkle (Loại bỏ Hallucination)
        valid_bull, pruned_bull, bull_metrics = self.pruner.audit_and_prune_claims(
            symbol, raw_bull_claims, agent_type="BULL"
        )
        valid_bear, pruned_bear, bear_metrics = self.pruner.audit_and_prune_claims(
            symbol, raw_bear_claims, agent_type="BEAR"
        )

        n_bull = len(valid_bull)
        n_bear = len(valid_bear)
        total_valid = n_bull + n_bear

        # BƯỚC 2: Tính toán Chỉ số Cân bằng Đối kháng BBI (Bull/Bear Balance Index)
        if total_valid > 0:
            diff = abs(n_bull - n_bear)
            bbi = 10.0 * (1.0 - (diff / total_valid))
        else:
            bbi = 0.0

        # Factual Accuracy Rate (FAR) và Hallucination Rate (HR) tổng hợp
        total_raw_claims = len(raw_bull_claims) + len(raw_bear_claims)
        total_pruned = len(pruned_bull) + len(pruned_bear)
        far_overall = round((total_valid / total_raw_claims * 100.0) if total_raw_claims > 0 else 100.0, 2)
        hr_overall = round((total_pruned / total_raw_claims * 100.0) if total_raw_claims > 0 else 0.0, 2)

        # Lấy thông số định lượng nếu có
        margin_of_safety = valuation_summary.margin_of_safety if valuation_summary else 0.10
        is_distressed = distress_assessment.is_distressed if distress_assessment else False
        is_manipulator = forensic_report.is_manipulator_likely if forensic_report else False

        context_payload = {
            "symbol": symbol,
            "margin_of_safety": margin_of_safety,
            "is_distressed": is_distressed,
            "is_manipulator": is_manipulator,
            "verified_bull_theses": valid_bull,
            "verified_bear_risks": valid_bear,
            "pruned_hallucinations_bull": pruned_bull,
            "pruned_hallucinations_bear": pruned_bear,
            "merkle_roots": {
                "bull_merkle": bull_metrics["merkle_root"],
                "bear_merkle": bear_metrics["merkle_root"]
            }
        }

        user_prompt = f"Phân xử tranh biện cho mã {symbol}.\n\nDỮ LIỆU ĐÃ QUA KIỂM TOÁN MẬT MÃ:\n{json.dumps(context_payload, ensure_ascii=False, indent=2)}"

        def fallback_generator():
            # Tính điểm sức khỏe thực chất
            avg_bull_impact = sum(c.get("impact_score", 7.0) for c in valid_bull) / max(n_bull, 1)
            avg_bear_severity = sum(c.get("severity_score", 7.0) for c in valid_bear) / max(n_bear, 1)

            # Phạt rủi ro
            penalty = avg_bear_severity * 0.75
            if is_manipulator:
                penalty += 2.5
            if is_distressed:
                penalty += 3.0

            raw_score = avg_bull_impact - penalty
            composite_score = round(max(1.0, min(10.0, raw_score + 3.0 if raw_score < 0 else raw_score + 2.0)), 1)

            # Phân loại hạng sức khỏe
            if is_manipulator:
                tier = FinancialHealthTier.MANIPULATION_RISK
            elif is_distressed or composite_score < 4.0:
                tier = FinancialHealthTier.DISTRESSED
            elif composite_score >= 7.5 and avg_bear_severity <= 6.5:
                tier = FinancialHealthTier.EXCELLENT
            elif composite_score >= 5.5:
                tier = FinancialHealthTier.STABLE
            else:
                tier = FinancialHealthTier.WATCHLIST

            # =========================================================================
            # CHUẨN HÓA LUẬT TÒA ÁN (Biên an toàn Graham):
            # Biên an toàn < 0 thì TUYỆT ĐỐI KHÔNG KHUYẾN NGHỊ MUA
            # =========================================================================
            if tier in [FinancialHealthTier.DISTRESSED, FinancialHealthTier.MANIPULATION_RISK]:
                action = RecommendationType.SELL
                summary = f"Doanh nghiệp tiềm ẩn rủi ro kiệt quệ tài chính hoặc bóp méo BCTC. Khuyến nghị BÁN / Thoát vị thế bảo toàn vốn."
            elif margin_of_safety < 0.0:
                # Thị giá cao hơn giá trị nội tại -> KHÔNG BAO GIỜ BUY!
                if margin_of_safety < -0.15:
                    action = RecommendationType.REDUCE
                    summary = f"Thị giá đang giao dịch cao hơn giá trị nội tại ({margin_of_safety*100:+.1f}%). Khuyến nghị HẠ TỶ TRỌNG để chốt lời / quản trị rủi ro."
                else:
                    action = RecommendationType.HOLD
                    summary = f"Thị giá tương đối ngang bằng giá trị nội tại (Biên an toàn {margin_of_safety*100:+.1f}% < 0). Khuyến nghị NẮM GIỮ theo dõi, không mở mua mới."
            elif tier == FinancialHealthTier.EXCELLENT and margin_of_safety >= 0.20:
                action = RecommendationType.STRONG_BUY
                summary = f"Doanh nghiệp đạt chuẩn Hạng A với con hào kinh tế vững chắc và biên an toàn chiết khấu hấp dẫn (+{margin_of_safety*100:.1f}%). Khuyến nghị MUA MẠNH."
            elif tier in [FinancialHealthTier.EXCELLENT, FinancialHealthTier.STABLE] and margin_of_safety >= 0.05:
                action = RecommendationType.BUY
                summary = f"Nền tảng tài chính ổn định kết hợp biên an toàn dương (+{margin_of_safety*100:.1f}%). Khuyến nghị MUA tích lũy từng phần."
            elif composite_score >= 4.5:
                action = RecommendationType.HOLD
                summary = f"Tình hình tài chính cân bằng, biên an toàn khiêm tốn. Khuyến nghị NẮM GIỮ theo dõi thêm tiến trình phục hồi."
            else:
                action = RecommendationType.REDUCE
                summary = f"Áp lực tài chính và biến động chi phí gia tăng. Khuyến nghị HẠ TỶ TRỌNG danh mục."

            debates_summary = []
            topic = "Tăng trưởng & Con hào kinh tế vs. Gánh nặng nợ & Biến động chu kỳ"
            bull_stance = valid_bull[0]["argument"] if valid_bull else "Không có luận cứ hợp lệ"
            bear_stance = valid_bear[0]["risk_factor"] if valid_bear else "Không có rủi ro đáng kể"
            verdict_text = f"Trọng tài ghi nhận cả tiềm năng lẫn rủi ro: Khuyến nghị {action.value} căn cứ trên biên an toàn {margin_of_safety*100:+.1f}%."

            debates_summary.append({
                "topic": topic,
                "bull_stance": bull_stance,
                "bear_stance": bear_stance,
                "arbiter_verdict": verdict_text
            })

            return {
                "agent": "DIRECTOR_ARBITER",
                "symbol": symbol,
                "conflicts_resolved": debates_summary,
                "investment_action": action.value,
                "margin_of_safety_ratio": round(margin_of_safety, 4),
                "health_tier": tier.value,
                "composite_health_score": composite_score,
                "executive_summary": summary
            }

        llm_decision = self.llm.generate_json(
            system_prompt=DIRECTOR_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            fallback_generator=fallback_generator
        )

        # Bảo đảm luật tòa án không bị vi phạm bởi bất kỳ output nào
        action_val = llm_decision.get("investment_action", "NAM_GIU")
        if margin_of_safety < 0.0 and action_val in ["MUA", "MUA_MANH", "BUY", "STRONG_BUY"]:
            action_val = RecommendationType.HOLD.value if margin_of_safety >= -0.15 else RecommendationType.REDUCE.value
            llm_decision["investment_action"] = action_val
            llm_decision["executive_summary"] += " (Lưu ý: Tòa án tự động chuẩn hóa về NẮM GIỮ/HẠ TỶ TRỌNG do Biên an toàn < 0)."

        final_report = {
            "symbol": symbol,
            "arbitration_result": llm_decision,
            "mathematical_audit": {
                "total_claims_analyzed": total_raw_claims,
                "verified_valid_claims": total_valid,
                "pruned_hallucinations": total_pruned,
                "factual_accuracy_rate_far": f"{far_overall}%",
                "hallucination_rate_hr": f"{hr_overall}%",
                "bull_bear_balance_index_bbi": f"{bbi:.2f} / 10.0",
                "bull_merkle_root": bull_metrics["merkle_root"],
                "bear_merkle_root": bear_metrics["merkle_root"]
            },
            "verified_arguments": {
                "bull": valid_bull,
                "bear": valid_bear
            },
            "pruned_arguments": {
                "bull": pruned_bull,
                "bear": pruned_bear
            }
        }

        return final_report
