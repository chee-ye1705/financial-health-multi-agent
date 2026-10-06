# -*- coding: utf-8 -*-
"""
tests/test_accounting_g1.py - Kiểm Thử Cổng Thẩm Định Nhận Thức G1 (Accounting Balance SAT)
Kiểm tra tính toàn vẹn và cân đối kế toán:
|Tổng tài sản - (Nợ phải trả + Vốn CSH)| / Tổng tài sản <= 2.0%
trên toàn bộ 15 bản ghi BCTC (2021-2023) của 5 mã (HPG, NVL, VNM, VCB, MWG).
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
import sqlite3
from src.config import DB_PATH, DEFAULT_CONFIG
from src.core.epistemic_gates import EpistemicGateStack

class TestAccountingGateG1(unittest.TestCase):

    def setUp(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row
        self.gates = EpistemicGateStack(DEFAULT_CONFIG)

    def tearDown(self):
        self.conn.close()

    def test_database_companies_count(self):
        """Kiểm tra có đủ 5 mã cổ phiếu chuẩn mực."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT symbol, company_name FROM companies ORDER BY symbol")
        rows = cursor.fetchall()
        symbols = [r["symbol"] for r in rows]
        self.assertEqual(len(symbols), 5)
        self.assertEqual(sorted(symbols), ["HPG", "MWG", "NVL", "VCB", "VNM"])

    def test_database_metrics_records_count(self):
        """Kiểm tra có đủ 15 bản ghi BCTC cho 3 năm 2021-2023."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM financial_metrics")
        count = cursor.fetchone()[0]
        self.assertEqual(count, 15)

    def test_g1_accounting_sat_all_records(self):
        """Kiểm định 100% bản ghi BCTC đều vượt qua Cổng G1 với sai số <= 2.0%."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM financial_metrics ORDER BY symbol, year")
        records = [dict(r) for r in cursor.fetchall()]

        for r in records:
            sym = r["symbol"]
            yr = r["year"]
            res = self.gates.gate_1_premise_normalizer(r)
            
            self.assertTrue(
                res.passed,
                f"Bản ghi [{sym} - {yr}] vi phạm G1 SAT: {res.message} (Evidence: {res.evidence})"
            )
            self.assertLessEqual(
                res.evidence["rel_diff"],
                DEFAULT_CONFIG.gates.g1_tolerance_accounting_gap,
                f"Bản ghi [{sym} - {yr}] sai lệch {res.evidence['rel_diff']*100:.2f}% > 2%"
            )

    def test_g1_rejects_unbalanced_data(self):
        """Kiểm thử Cổng G1 bắt buộc phải phát hiện và từ chối số liệu kế toán mất cân đối."""
        fake_bad_record = {
            "total_assets": 100000.0,
            "total_liabilities": 50000.0,
            "equity": 20000.0,  # 50,000 + 20,000 = 70,000 != 100,000 (Lệch 30%)
            "revenue": 50000.0
        }
        res = self.gates.gate_1_premise_normalizer(fake_bad_record)
        self.assertFalse(res.passed)
        self.assertIn("Lệch", res.message)
        self.assertGreater(res.evidence["rel_diff"], 0.02)

if __name__ == "__main__":
    unittest.main()
