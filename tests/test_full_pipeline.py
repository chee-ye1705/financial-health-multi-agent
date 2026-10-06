# -*- coding: utf-8 -*-
"""
tests/test_full_pipeline.py - Kiểm Thử Toàn Diện Tích Hợp Toàn Bộ Pipeline 5 Mã Cổ Phiếu
Chạy tự động hóa toàn bộ 5 Trụ cột KMS cho: HPG, NVL, VNM, VCB, MWG.
Kiểm tra tính nhất quán, tính toàn vẹn Merkle DAG, và độ ổn định của hệ thống.
"""

import sys
import os
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import unittest
from src.pipeline import KMSPipeline
from src.config import DB_PATH

class TestFullIntegratedPipeline(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.pipeline = KMSPipeline(DB_PATH)
        cls.symbols = ["HPG", "NVL", "VNM", "VCB", "MWG"]

    @classmethod
    def tearDownClass(cls):
        cls.pipeline.close()

    def test_pipeline_execution_all_symbols(self):
        """Kiểm thử chạy trọn vẹn luồng cho tất cả 5 mã cổ phiếu."""
        for sym in self.symbols:
            with self.subTest(symbol=sym):
                res = self.pipeline.run_analysis(sym, target_year=2023)

                # 1. Kiểm tra cấu trúc kết quả
                self.assertEqual(res["symbol"], sym)
                self.assertEqual(res["year"], 2023)
                self.assertIsNotNone(res["prior_year"])
                self.assertTrue(res["is_prior_real"])

                # 2. Kiểm tra Cổng G1 SAT
                self.assertTrue(res["gate_1_accounting_sat"]["passed"])

                # 3. Kiểm tra Cổng G3 Factor DAG Acyclic
                self.assertTrue(res["factor_dag"]["is_acyclic_dag"])
                self.assertEqual(len(res["factor_dag"]["cycles_detected"]), 0)

                # 4. Kiểm tra Kiểm toán Mật mã Merkle Pruner
                self.assertEqual(res["mathematical_audit"]["factual_accuracy_rate_far"], "100.0%")
                self.assertEqual(res["mathematical_audit"]["hallucination_rate_hr"], "0.0%")
                self.assertTrue(res["mathematical_audit"]["bull_merkle_root"].startswith("MRK_") or res["mathematical_audit"]["bull_merkle_root"].startswith("HASH_DEDUC_"))
                self.assertTrue(res["mathematical_audit"]["bear_merkle_root"].startswith("MRK_") or res["mathematical_audit"]["bear_merkle_root"].startswith("HASH_DEDUC_"))

                # 5. Kiểm tra Cổng G8 Merkle Ledger
                self.assertTrue(res["merkle_verified"])
                self.assertEqual(len(res["merkle_root_hash"]), 64)
                self.assertGreaterEqual(len(res["ledger_chain"]), 10)

                # 6. Kiểm tra Phán quyết & Cố vấn
                arb = res["arbitration_result"]
                self.assertIn("investment_action", arb)
                self.assertIn("composite_health_score", arb)
                adv = res["advisory_report"]
                self.assertGreater(adv["stop_loss_price"], 0.0)

    def test_pipeline_year_synchronization(self):
        """Kiểm tra pipeline đồng bộ hóa chính xác niên độ phân tích sang Bull và Bear Agent."""
        res_2022 = self.pipeline.run_analysis("HPG", target_year=2022)
        self.assertEqual(res_2022["year"], 2022)
        
        # Bull Agent phải trích xuất đúng ROE năm 2022 (8.8%), không phải 2023 (6.6%)
        bull_claims = res_2022["bull_output"]["arguments"]
        self.assertIn("2022", bull_claims[0]["metric_cited"])
        self.assertIn("8.8", bull_claims[0]["metric_cited"])

        # Bear Agent phải trích xuất đúng nợ vay 2022 (46,749), không phải 2023 (52,360)
        bear_claims = res_2022["bear_output"]["arguments"]
        self.assertIn("2022", bear_claims[0]["metric_cited"])
        self.assertIn("46,749", bear_claims[0]["metric_cited"])

    def test_pipeline_get_available_symbols(self):
        """Kiểm tra hàm truy vấn danh mục mã cổ phiếu từ SQLite."""
        syms = self.pipeline.get_available_symbols()
        self.assertEqual(len(syms), 5)
        self.assertEqual(syms, ["HPG", "MWG", "NVL", "VCB", "VNM"])

if __name__ == "__main__":
    unittest.main()
