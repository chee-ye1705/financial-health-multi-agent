# -*- coding: utf-8 -*-
"""
src/pipeline.py - Bộ Điều Phối Toàn Diện Hệ Thống Quản Trị Tri Thức (KMS Pipeline exp_v1)
Tích hợp trọn vẹn 5 Trụ cột KMS:
Trụ cột 1: CSDL SQLite Đa năm (2021-2023) cho 05 mã (HPG, NVL, VNM, VCB, MWG) & Knowledge Vault
Trụ cột 2: Cổng G1 Accounting SAT & Băm Tiền đề SHA-256
Trụ cột 3: Factor DAG DuPont 5 bước (Tarjan SCC) & 4 Mô hình Định lượng (Altman Z'', Ohlson, Beneish, Piotroski) kèm prior t-1 thật từ CSDL
Trụ cột 4: Mật mã Kép (Merkle Pruner cắt tỉa ảo giác + Merkle Ledger G8 niêm phong 64-hex) & Chuẩn hóa luật Tòa án (Biên an toàn < 0 không BUY)
Trụ cột 5: Sẵn sàng kết nối giao diện CLI runner và Streamlit 4 Tab
"""

import sys
import os
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import sqlite3
import json
from typing import Dict, Any, List, Optional

from src.config import DB_PATH, DEFAULT_CONFIG, RecommendationType, FinancialHealthTier
from src.core.epistemic_gates import EpistemicGateStack
from src.core.factor_dag import FactorDAGEngine
from src.core.merkle_ledger import MerkleAuditLedger
from src.models.financial_ratios import FinancialRatioAnalyzer
from src.models.distress_models import CorporateDistressPredictor
from src.models.forensic_models import ForensicAccountingScanner
from src.models.valuation_models import IntrinsicValuationEngine
from src.agents.llm_client import LLMClient
from src.agents.bull_agent import BullAgent
from src.agents.bear_agent import BearAgent
from src.agents.director_agent import DirectorAgent
from src.advisory.recommendation import InvestmentAdvisorySynthesizer
from src.advisory.target_price import TargetPriceModeler
from src.advisory.risk_hedging import RiskHedgingAdvisor

class KMSPipeline:
    """Động cơ điều phối phân tích đầu tư đa tác nhân mô hình lai đối kháng và kiểm toán mật mã."""

    def __init__(self, db_path: Path = DB_PATH, config = DEFAULT_CONFIG):
        self.db_path = db_path
        self.config = config
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        
        self.gates = EpistemicGateStack(config=config)
        self.valuation_engine = IntrinsicValuationEngine(assumptions=config.valuation)
        self.llm_client = LLMClient()
        
        self.bull_agent = BullAgent(self.llm_client)
        self.bear_agent = BearAgent(self.llm_client)
        self.director_agent = DirectorAgent(self.llm_client, self.conn)

    def extract_fact_sheet(self, symbol: str) -> Dict[str, Any]:
        """
        Trích xuất toàn bộ hồ sơ dữ liệu kiểm toán và kho tiền đề băm SHA-256 từ CSDL.
        Bao gồm:
        - Hồ sơ doanh nghiệp & phân loại ngành
        - BCTC chuỗi 3 năm (2021-2023)
        - Thuyết minh BCTC trọng yếu kèm mã băm
        - Toàn bộ danh mục tiền đề trong Knowledge Vault
        """
        sym = symbol.upper().strip()
        cursor = self.conn.cursor()

        # 1. Thông tin doanh nghiệp
        cursor.execute("SELECT * FROM companies WHERE symbol = ?", (sym,))
        comp_row = cursor.fetchone()
        if not comp_row:
            raise ValueError(f"Không tìm thấy mã '{sym}' trong CSDL. Vui lòng chạy seed_data trước.")
        company_info = dict(comp_row)

        # 2. Chuỗi BCTC đa năm
        cursor.execute("SELECT * FROM financial_metrics WHERE symbol = ? ORDER BY year ASC", (sym,))
        fin_rows = cursor.fetchall()
        financial_records = [dict(r) for r in fin_rows]

        # 3. Thuyết minh BCTC
        cursor.execute("SELECT * FROM financial_footnotes WHERE symbol = ? ORDER BY year ASC", (sym,))
        fn_rows = cursor.fetchall()
        footnotes = []
        for r in fn_rows:
            d = dict(r)
            cursor.execute(
                "SELECT hash_code FROM knowledge_vault WHERE symbol = ? AND year = ? AND category = ?",
                (sym, d["year"], f"FOOTNOTE_{d['category']}")
            )
            h = cursor.fetchone()
            d["hash_code"] = h[0] if h else ""
            footnotes.append(d)

        # 4. Toàn bộ tiền đề đã băm trong Knowledge Vault
        cursor.execute("SELECT year, metric_name, hash_code FROM knowledge_vault WHERE symbol = ?", (sym,))
        vault_premises = {f"{r['year']}_{r['metric_name']}": r['hash_code'] for r in cursor.fetchall()}

        return {
            "company_info": company_info,
            "financial_records": financial_records,
            "footnotes": footnotes,
            "vault_premises": vault_premises
        }

    def get_available_symbols(self) -> List[str]:
        """Lấy danh sách tất cả các mã cổ phiếu hiện có trong CSDL."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT symbol FROM companies ORDER BY symbol ASC")
        return [r["symbol"] for r in cursor.fetchall()]

    def run_analysis(self, symbol: str, target_year: int = 2023) -> Dict[str, Any]:
        """
        Thực thi trọn vẹn chu trình 5 Trụ cột KMS cho một mã cổ phiếu.
        """
        sym = symbol.upper().strip()
        print("\n" + "=" * 80)
        print(f"[*] KHOI DONG HE THONG QUAN TRI TRI THUC (KMS EXP_V1): [{sym}] - NIEN DO {target_year}")
        print("=" * 80)

        # Khởi tạo Sổ cái Merkle Audit Ledger
        ledger = MerkleAuditLedger(asset_ticker=sym)

        # BƯỚC 1: Trích xuất Fact Sheet từ CSDL SQLite
        print(f"\n[TRỤ CỘT 1] Trich xuat Kho Tri thuc CSDL da nam cho ma {sym}...")
        fact_sheet = self.extract_fact_sheet(sym)
        comp = fact_sheet["company_info"]
        records = fact_sheet["financial_records"]
        
        # Xác định bản ghi năm hiện tại và năm trước (t-1)
        curr_rec = None
        prior_rec = None
        for i, r in enumerate(records):
            if r["year"] == target_year:
                curr_rec = r
                if i > 0:
                    prior_rec = records[i - 1]
                break

        if not curr_rec:
            curr_rec = records[-1]
            prior_rec = records[-2] if len(records) >= 2 else None

        # Đồng bộ hóa target_year vào fact_sheet để các agent phân tích đúng niên độ
        fact_sheet["target_year"] = curr_rec["year"]

        print(f"    -> Doanh nghiệp: {comp['company_name']} ({comp['industry']}) | Sàn: {comp['exchange']}")
        print(f"    -> Niên độ đánh giá t = {curr_rec['year']} | Niên độ t-1 thật từ DB = {prior_rec['year'] if prior_rec else 'Không có'}")
        
        ledger.append_record(
            "DATA_INGESTION",
            "KNOWLEDGE_DB",
            {"symbol": sym, "year": curr_rec["year"], "has_prior": prior_rec is not None}
        )

        # BƯỚC 2: Thẩm định Cổng G1 (Accounting SAT & Normalizer)
        print(f"\n[TRỤ CỘT 2] Tham dinh Cong G1: Kiem tra Can doi Ke toan (|diff| <= 2%)...")
        g1_res = self.gates.gate_1_premise_normalizer(curr_rec)
        print(f"    -> G1 Result: {'THONG QUA' if g1_res.passed else 'THAT BAI'} | {g1_res.message}")
        ledger.append_record("GATE_1_ACCOUNTING_SAT", "G1_NORMALIZER", g1_res.evidence)

        # BƯỚC 3: Phân rã Factor DAG (DuPont 5 bước & Thuật toán Tarjan SCC)
        print(f"\n[TRỤ CỘT 3] Phan ra Do thi Nhan to DuPont 5-Tier & Thuat toan Tarjan Cycle Breaker...")
        factor_dag = FactorDAGEngine()
        dupont_res = factor_dag.compute_dupont_5_tier(curr_rec)
        g3_res = self.gates.gate_3_factor_dag_integrity(dupont_res["is_acyclic_dag"], dupont_res["cycles_detected"])
        print(f"    -> DuPont 5 ROE = {dupont_res['computed_roe']*100:.2f}% (Tax: {dupont_res['tax_burden']:.2f}, Int: {dupont_res['interest_burden']:.2f}, EBITm: {dupont_res['ebit_margin']:.2f}, ATurn: {dupont_res['asset_turnover']:.2f}, Lev: {dupont_res['financial_leverage']:.2f})")
        print(f"    -> Tarjan Acyclic DAG: {'HOP LE (Khong co chu trinh)' if g3_res.passed else 'PHAT HIEN CHU TRINH'}")
        ledger.append_record("GATE_3_FACTOR_DAG", "FACTOR_DAG", dupont_res)

        # BƯỚC 4: Các Mô hình Định lượng Cốt lõi (Kèm số liệu t-1 THẬT từ CSDL!)
        print(f"\n[TRỤ CỘT 3] Khoi chay 4 Mo hinh Dinh luong & Dinh gia DCF Monte Carlo...")
        ratios = FinancialRatioAnalyzer.analyze(curr_rec)
        distress = CorporateDistressPredictor.evaluate(curr_rec, prior=prior_rec)
        
        # Điểm mấu chốt: Truyền prior_rec thật từ SQLite vào ForensicAccountingScanner!
        forensic = ForensicAccountingScanner.evaluate(curr_rec, prior=prior_rec)
        valuation = self.valuation_engine.evaluate(curr_rec, market_price=curr_rec.get("market_price", 25.0), beta=curr_rec.get("beta", 1.0))

        print(f"    + Ty so tai chinh: ROE = {ratios.roe*100:.1f}%, FCF = {ratios.free_cash_flow:,.0f} ty, ICR = {ratios.interest_coverage_ratio:.1f}x")
        print(f"    + Canh bao kiet que: Altman Z = {distress.altman_z:.2f} ({distress.altman_z_zone}), Altman Z'' = {distress.altman_z_double_prime:.2f} ({distress.altman_z_double_prime_zone}), Ohlson = {distress.bankruptcy_probability:.1f}%")
        print(f"    + Ke toan phap y (So lieu t-1 that: {forensic.is_prior_real}): Piotroski F-Score = {forensic.piotroski_f_score}/9 ({forensic.piotroski_tier}), Beneish M-Score = {forensic.beneish_m_score:.2f} ({'CANH BAO GIAN LAN' if forensic.is_manipulator_likely else 'An toan'})")
        print(f"    + Dinh gia noi tai: DCF = {valuation.dcf_intrinsic_value:,.1f}, RIM = {valuation.residual_income_value:,.1f}, Blended Target = {valuation.blended_target_price:,.1f} (Thi gia: {valuation.current_market_price:,.1f}, Bien an toan: {valuation.margin_of_safety*100:+.1f}%)")

        ledger.append_record("RATIO_ANALYSIS", "RATIO_ANALYZER", ratios.__dict__)
        ledger.append_record("DISTRESS_ANALYSIS", "DISTRESS_MODEL", distress.__dict__)
        ledger.append_record("FORENSIC_ANALYSIS", "FORENSIC_MODEL", {"f_score": forensic.piotroski_f_score, "m_score": forensic.beneish_m_score, "is_prior_real": forensic.is_prior_real})
        ledger.append_record("VALUATION_ANALYSIS", "VALUATION_MODEL", valuation.__dict__)

        # Thẩm định Cổng G2, G5, G6
        g2_res = self.gates.gate_2_epistemic_orthogonality(["Fundamental", "Forensic", "Valuation", "MacroStress"])
        g5_res = self.gates.gate_5_quantitative_verification(valuation.dcf_intrinsic_value, valuation.current_market_price)
        g6_res = self.gates.gate_6_macro_stress_testing(curr_rec.get("ebit", 1.0), curr_rec.get("interest_expense", 0.1), curr_rec.get("total_debt", 1.0))

        # BƯỚC 5: Tranh biện Đối kháng Multi-Agent (Bull vs Bear)
        print(f"\n[TRỤ CỘT 4] Kich hoat Dau truong Tranh bien Doi khang: Bull Agent vs Bear Agent...")
        bull_output = self.bull_agent.analyze(sym, fact_sheet)
        bear_output = self.bear_agent.analyze(sym, fact_sheet)

        n_bull = len(bull_output.get("arguments", []))
        n_bear = len(bear_output.get("arguments", []))
        print(f"    -> Bull Agent de xuat {n_bull} luan diem tang truong (Moat: {bull_output.get('economic_moat_rating')}).")
        print(f"    -> Bear Agent phan bien {n_bear} yeu to rui ro trong yeu (Do nghiem trong: {bear_output.get('bearish_severity_score')}/10).")

        ledger.append_record("BULL_THESIS", "BULL_AGENT", bull_output)
        ledger.append_record("BEAR_AUDIT", "BEAR_AGENT", bear_output)

        # BƯỚC 6: Kiểm toán Merkle Pruner & Giám Đốc Phân Xử (Chuẩn hóa Luật Biên An Toàn!)
        print(f"\n[TRỤ CỘT 4] Giam doc Agent: Kiem toan Cat tia Merkle Pruner & Phan xu Toa an...")
        director_report = self.director_agent.arbitrate(
            symbol=sym,
            bull_output=bull_output,
            bear_output=bear_output,
            valuation_summary=valuation,
            distress_assessment=distress,
            forensic_report=forensic
        )

        arb = director_report["arbitration_result"]
        audit = director_report["mathematical_audit"]
        action_chosen = arb["investment_action"]
        health_tier_chosen = arb.get("health_tier", FinancialHealthTier.STABLE.value)

        print(f"    -> Kiem toan Mat ma Merkle:")
        print(f"       + FAR (Factual Accuracy Rate): {audit['factual_accuracy_rate_far']}")
        print(f"       + HR (Hallucination Rate): {audit['hallucination_rate_hr']}")
        print(f"       + BBI (Bull/Bear Balance Index): {audit['bull_bear_balance_index_bbi']}")
        print(f"       + Bull Merkle Root: {audit['bull_merkle_root']}")
        print(f"       + Bear Merkle Root: {audit['bear_merkle_root']}")
        print(f"    -> Phan quyet Toa an Arbiter: {action_chosen} | Xep hang: {health_tier_chosen}")
        print(f"    -> Tom luoc: {arb['executive_summary']}")

        ledger.append_record("MERKLE_PRUNING_AUDIT", "MERKLE_PRUNER", audit)
        ledger.append_record("COURT_JUDGMENT", "COURT_ARBITER", arb)

        # BƯỚC 7: Cố vấn Chiến lược & Kế hoạch Phòng hộ Rủi ro (G7)
        print(f"\n[TRỤ CỘT 4 & 5] Xay dung Bao cao Co van Chien luoc & Ke hoach Phong ho...")
        rec_enum = RecommendationType(action_chosen) if action_chosen in [e.value for e in RecommendationType] else RecommendationType.HOLD
        tier_enum = FinancialHealthTier(health_tier_chosen) if health_tier_chosen in [e.value for e in FinancialHealthTier] else FinancialHealthTier.STABLE

        class JudgmentWrapper:
            def __init__(self, rec, tier, score, verdict, debates, scenarios):
                self.recommended_action = rec
                self.health_tier = tier
                self.composite_health_score = score
                self.court_verdict = verdict
                self.key_debates = debates
                self.scenario_probabilities = scenarios

        scenarios = {
            "Kịch bản Tích cực (Bull Case)": 0.50 if rec_enum in [RecommendationType.STRONG_BUY, RecommendationType.BUY] else 0.20,
            "Kịch bản Cơ sở (Base Case)": 0.35 if rec_enum in [RecommendationType.STRONG_BUY, RecommendationType.BUY] else 0.45,
            "Kịch bản Thận trọng (Bear Case)": 0.15 if rec_enum in [RecommendationType.STRONG_BUY, RecommendationType.BUY] else 0.35,
        }
        debates_list = [c.get("arbiter_verdict", "") for c in arb.get("conflicts_resolved", [])]

        judgment_wrapper = JudgmentWrapper(
            rec=rec_enum,
            tier=tier_enum,
            score=arb.get("composite_health_score", 7.0),
            verdict=arb.get("executive_summary", ""),
            debates=debates_list,
            scenarios=scenarios
        )

        alloc_weight = 10.0 if rec_enum == RecommendationType.STRONG_BUY else (7.0 if rec_enum == RecommendationType.BUY else (3.0 if rec_enum == RecommendationType.HOLD else 0.0))
        advisory_report = InvestmentAdvisorySynthesizer.generate_report(
            ticker=sym,
            company_name=comp["company_name"],
            judgment=judgment_wrapper,
            valuation=valuation,
            ratios=ratios,
            allocation_weight=alloc_weight
        )

        target_corridor = TargetPriceModeler.build_corridor(valuation, advisory_report.stop_loss_price)
        hedging_plan = RiskHedgingAdvisor.design_hedging_plan(
            rec=rec_enum,
            tier=tier_enum,
            current_price=valuation.current_market_price,
            target_price=valuation.blended_target_price,
            stop_loss=advisory_report.stop_loss_price,
            beta=curr_rec.get("beta", 1.0)
        )

        ledger.append_record("FINAL_ADVISORY", "STRATEGIC_ADVISORY", advisory_report.__dict__)

        # BƯỚC 8: Cổng G8: Niêm phong Sổ cái Merkle DAG Ledger 64-hex
        print(f"\n[TRỤ CỘT 4] Niem phong So cai Merkle DAG Ledger (Cong G8)...")
        is_ledger_valid, violations = ledger.verify_integrity()
        g8_res = self.gates.gate_8_merkle_settlement(is_ledger_valid, ledger.root_hash)
        print(f"    -> G8 Merkle Root (64-hex): {ledger.root_hash}")
        print(f"    -> Toan ven So cai: {'100% HOAN HAO (Tamper-proof)' if is_ledger_valid else 'VI PHAM: ' + str(violations)}")

        # Tổng hợp kết quả hoàn chỉnh
        final_result = {
            "symbol": sym,
            "company_name": comp["company_name"],
            "industry": comp["industry"],
            "sector": comp["sector"],
            "exchange": comp["exchange"],
            "is_financial_institution": comp.get("is_financial_institution", 0),
            "year": curr_rec["year"],
            "prior_year": prior_rec["year"] if prior_rec else None,
            "is_prior_real": forensic.is_prior_real,
            
            # G1 & G8
            "gate_1_accounting_sat": g1_res.__dict__,
            "gate_8_merkle_settlement": g8_res.__dict__,
            "merkle_root_hash": ledger.root_hash,
            "merkle_verified": is_ledger_valid,
            "ledger_chain": [
                {
                    "node_id": n.node_id,
                    "step_name": n.step_name,
                    "engine_source": n.engine_source,
                    "current_hash": n.current_hash,
                    "parent_hashes": n.parent_hashes
                } for n in ledger.nodes
            ],

            # G3 Factor DAG
            "factor_dag": dupont_res,

            # 4 Mô hình định lượng
            "ratios": ratios.__dict__,
            "distress_assessment": distress.__dict__,
            "forensic_report": forensic.__dict__,
            "valuation_summary": valuation.__dict__,

            # Cổng khác
            "gates_evaluation": {
                "G1": g1_res.__dict__,
                "G2": g2_res.__dict__,
                "G3": g3_res.__dict__,
                "G5": g5_res.__dict__,
                "G6": g6_res.__dict__,
                "G7": self.gates.gate_7_strategic_advisory_synthesis(
                    arb.get("composite_health_score", 7.0),
                    valuation.margin_of_safety,
                    (1 if distress.is_distressed else 0) + (1 if forensic.is_manipulator_likely else 0)
                ).__dict__,
                "G8": g8_res.__dict__
            },

            # Tranh biện & Cắt tỉa Merkle
            "bull_output": bull_output,
            "bear_output": bear_output,
            "mathematical_audit": audit,
            "verified_arguments": director_report["verified_arguments"],
            "pruned_arguments": director_report["pruned_arguments"],

            # Phán quyết & Cố vấn
            "arbitration_result": arb,
            "advisory_report": advisory_report.__dict__,
            "target_corridor": target_corridor.__dict__,
            "hedging_plan": hedging_plan.__dict__,

            # Fact sheet nguồn
            "fact_sheet": fact_sheet
        }

        print("\n" + "=" * 80)
        print(f"[V] HOAN TAT PHAN TICH: [{sym}]")
        print(f"    - Khuyen nghi: {action_chosen}")
        print(f"    - Thi gia: {valuation.current_market_price:,.1f} | Gia muc tieu: {valuation.blended_target_price:,.1f} (Bien an toan: {valuation.margin_of_safety*100:+.1f}%)")
        print(f"    - Diem suc khoe: {arb.get('composite_health_score')}/10 ({health_tier_chosen})")
        print(f"    - Cat lo Stop-Loss: {advisory_report.stop_loss_price:,.1f} | Ty trong de xuat: {alloc_weight:.1f}%")
        print(f"    - Merkle Root 64-hex: {ledger.root_hash}")
        print("=" * 80 + "\n")

        return final_result

    def close(self):
        self.conn.close()

# Alias
StockAnalysisPipeline = KMSPipeline
