# -*- coding: utf-8 -*-
"""
src/core/epistemic_gates.py - 8 Cổng Thẩm Định Nhận Thức Tối Cao (G1 - G8)
Tích hợp chuẩn mực kiểm chứng đa tầng:
G1: Tiền đề kế toán & Accounting SAT (|Tài sản - (Nợ + Vốn CSH)| <= 2%)
G2: Tính trực giao nhận thức (Đa chiến lược)
G3: Tính phi chu trình Đồ thị nhân tố (Tarjan SCC)
G4: Tòa án phản ví dụ Red-Team (Altman Z, Beneish M)
G5: Thẩm định lượng hóa định giá DCF
G6: Stress-test sốc vĩ mô (Lãi suất +300 bps)
G7: Phán quyết đầu tư chuẩn hóa Biên An Toàn (MoS < 0 KHÔNG khuyến nghị Mua)
G8: Niêm phong Mật mã Merkle DAG 64-hex
"""

from dataclasses import dataclass
from typing import Any, Dict, List
from src.config import DEFAULT_CONFIG, RecommendationType, KMSConfig

@dataclass
class GateExecutionResult:
    gate_id: str
    gate_name: str
    passed: bool
    score: float
    message: str
    evidence: Dict[str, Any]

class EpistemicGateStack:
    """Ngăn xếp 8 Cổng Kiểm Thẩm Nhận Thức chuẩn mực Toán - Tin."""

    def __init__(self, config: KMSConfig = DEFAULT_CONFIG):
        self.config = config

    def gate_1_premise_normalizer(self, raw_data: Dict[str, Any]) -> GateExecutionResult:
        """G1: Kiểm tra tính toàn vẹn và cân đối kế toán của Báo cáo tài chính."""
        assets = float(raw_data.get("total_assets", 0.0))
        liabilities = float(raw_data.get("total_liabilities", 0.0))
        equity = float(raw_data.get("equity", raw_data.get("total_equity", 0.0)))
        rev = float(raw_data.get("revenue", 0.0))

        # Phương trình kế toán: Tài sản = Nợ phải trả + Vốn CSH
        diff = abs(assets - (liabilities + equity))
        rel_diff = diff / max(assets, 1.0)
        is_balanced = rel_diff <= self.config.gates.g1_tolerance_accounting_gap
        has_positive_rev = rev > 0
        has_positive_assets = assets > 0

        passed = is_balanced and has_positive_rev and has_positive_assets
        score = 1.0 if passed else max(0.0, 1.0 - rel_diff * 10.0)

        msg = (
            f"Cân đối kế toán hợp lệ (Lệch: {rel_diff*100:.3f}% <= {self.config.gates.g1_tolerance_accounting_gap*100:.1f}%)"
            if passed else
            f"Cảnh báo vi phạm G1 SAT: Lệch bảng cân đối {rel_diff*100:.2f}% (Tài sản: {assets:,.0f} vs Nguồn vốn: {liabilities+equity:,.0f})"
        )

        return GateExecutionResult(
            gate_id="G1",
            gate_name="Financial Premise Normalizer & Accounting SAT",
            passed=passed,
            score=round(score, 4),
            message=msg,
            evidence={
                "rel_diff": rel_diff,
                "assets": assets,
                "liabilities": liabilities,
                "equity": equity,
                "diff": diff
            }
        )

    def gate_2_epistemic_orthogonality(self, perspectives: List[str]) -> GateExecutionResult:
        """G2: Đảm bảo đa nhánh phân tích trực giao, tránh thiên lệch nhận thức."""
        required = {"Fundamental", "Forensic", "Valuation", "MacroStress"}
        present = set(perspectives)
        coverage = len(present.intersection(required)) / len(required)
        passed = coverage >= 0.75

        return GateExecutionResult(
            gate_id="G2",
            gate_name="Epistemic Orthogonality & Multi-Strategy Gate",
            passed=passed,
            score=coverage,
            message=f"Độ bao phủ trực giao: {coverage*100:.1f}% ({len(present.intersection(required))}/{len(required)} trục)",
            evidence={"perspectives": list(present), "coverage": coverage}
        )

    def gate_3_factor_dag_integrity(self, is_dag: bool, cycles: List[List[str]]) -> GateExecutionResult:
        """G3: Kiểm định tính phi chu trình của cây nhân tố tài chính (Tarjan Algorithm)."""
        passed = is_dag and len(cycles) == 0
        return GateExecutionResult(
            gate_id="G3",
            gate_name="Factor DAG & Tarjan Cycle Breaker",
            passed=passed,
            score=1.0 if passed else 0.0,
            message="Đồ thị nhân tố hợp lệ, bảo đảm tính phi chu trình (DAG)" if passed else f"Phát hiện chu trình đệ quy: {cycles}",
            evidence={"is_dag": is_dag, "cycles_detected": cycles}
        )

    def gate_4_red_team_counterexample_court(
        self,
        bull_verdict: str,
        distress_score: float,
        beneish_m: float,
        fcf_negative_years: int
    ) -> GateExecutionResult:
        """G4: Tòa án phản ví dụ Red-Team săn lùng tử huyệt kiệt quệ tài chính hoặc bóp méo BCTC."""
        violations = []
        if distress_score < self.config.distress.altman_z_grey_lower:
            violations.append(f"Z-Score ({distress_score:.2f}) rơi vào vùng nguy cơ kiệt quệ tài chính")
        if beneish_m > self.config.distress.beneish_manipulation_threshold:
            violations.append(f"Beneish M-Score ({beneish_m:.2f}) cảnh báo gian lận / bóp méo lợi nhuận")
        if fcf_negative_years >= 3:
            violations.append("Dòng tiền tự do (FCF) âm liên tục 3 năm")

        passed = (len(violations) == 0)
        return GateExecutionResult(
            gate_id="G4",
            gate_name="Red-Team Forensic Counterexample Court",
            passed=passed,
            score=max(0.0, 1.0 - len(violations) * 0.33),
            message="Vượt qua sát hạch Red-Team" if passed else "; ".join(violations),
            evidence={"violations": violations, "distress_score": distress_score, "beneish_m": beneish_m}
        )

    def gate_5_quantitative_verification(self, dcf_value: float, market_price: float) -> GateExecutionResult:
        """G5: Kiểm chứng tính hợp lý của mô hình định lượng định giá."""
        valid_val = (dcf_value > 0) and not (dcf_value != dcf_value)
        reasonable_range = (0.05 * market_price <= dcf_value <= 20.0 * market_price) if market_price > 0 else valid_val
        passed = valid_val and reasonable_range

        return GateExecutionResult(
            gate_id="G5",
            gate_name="Quantitative Multi-Tier Verifier Stack",
            passed=passed,
            score=1.0 if passed else 0.0,
            message=f"Định giá DCF ({dcf_value:,.1f}) hội tụ trong dải khả tín thị trường" if passed else "Định giá DCF phân kỳ kỳ dị / phi thực tế",
            evidence={"dcf_value": dcf_value, "market_price": market_price}
        )

    def gate_6_macro_stress_testing(
        self,
        ebit: float,
        interest_expense: float,
        debt: float
    ) -> GateExecutionResult:
        """G6: Stress-test cú sốc lãi suất tăng 300 bps và kiểm tra Stressed ICR."""
        shock_bps = self.config.gates.g6_interest_rate_shock_bps / 10000.0
        stressed_interest = interest_expense + (debt * shock_bps)
        icr_stressed = (ebit / stressed_interest) if stressed_interest > 0 else 999.0

        passed = icr_stressed >= 1.5
        return GateExecutionResult(
            gate_id="G6",
            gate_name="Macro Stress Testing Inversion (+300 bps)",
            passed=passed,
            score=min(1.0, max(0.0, icr_stressed / 3.0)),
            message=f"Hệ số phủ lãi vay sau cú sốc (Stressed ICR): {icr_stressed:.2f}x" + (
                " (Đạt chuẩn an toàn >= 1.5x)" if passed else " (Nguy cơ áp lực nợ khi lãi suất tăng)"
            ),
            evidence={"stressed_icr": icr_stressed, "stressed_interest": stressed_interest, "shock_bps": shock_bps}
        )

    def gate_7_strategic_advisory_synthesis(
        self,
        composite_score: float,
        margin_of_safety: float,
        red_flags_count: int
    ) -> GateExecutionResult:
        """
        G7: Phán quyết tư vấn chiến lược đầu tư.
        QUY TẮC CHUẨN HÓA BIÊN AN TOÀN (Benjamin Graham):
        - Nếu Biên an toàn < 0 (thị giá cao hơn giá trị nội tại): TUYỆT ĐỐI KHÔNG khuyến nghị MUA hoặc MUA MẠNH!
        """
        if red_flags_count >= 2:
            rec = RecommendationType.SELL
        elif red_flags_count == 1:
            rec = RecommendationType.REDUCE
        elif margin_of_safety < 0.0:
            # Biên an toàn âm -> Không bao giờ BUY
            if margin_of_safety < -0.15:
                rec = RecommendationType.REDUCE
            else:
                rec = RecommendationType.HOLD
        elif composite_score >= 7.5 and margin_of_safety >= 0.20:
            rec = RecommendationType.STRONG_BUY
        elif composite_score >= 6.0 and margin_of_safety >= 0.05:
            rec = RecommendationType.BUY
        elif composite_score >= 4.5:
            rec = RecommendationType.HOLD
        else:
            rec = RecommendationType.REDUCE

        passed = True
        return GateExecutionResult(
            gate_id="G7",
            gate_name="Dynamic Portfolio & Strategic Advisory",
            passed=passed,
            score=composite_score / 10.0,
            message=f"Khuyến nghị phán quyết: {rec.value} (Biên an toàn: {margin_of_safety*100:+.1f}%)",
            evidence={"recommendation": rec.value, "margin_of_safety": margin_of_safety, "composite_score": composite_score}
        )

    def gate_8_merkle_settlement(self, is_ledger_valid: bool, root_hash: str) -> GateExecutionResult:
        """G8: Niêm phong sổ cái mật mã Merkle DAG (64-character SHA-256)."""
        passed = is_ledger_valid and (len(root_hash) == 64)
        return GateExecutionResult(
            gate_id="G8",
            gate_name="Merkle DAG Audit Settlement",
            passed=passed,
            score=1.0 if passed else 0.0,
            message=f"Niêm phong mật mã Merkle thành công: {root_hash[:16]}... ({len(root_hash)} ký tự hex)" if passed else "Lỗi niêm phong Merkle Ledger",
            evidence={"root_hash": root_hash, "is_valid": is_ledger_valid}
        )
