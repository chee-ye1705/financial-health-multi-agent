# -*- coding: utf-8 -*-
"""
tests/test_factor_dag.py - Kiểm Thử Đồ Thị Nhân Tố Factor DAG & Thuật Toán Tarjan
Kiểm tra:
1. Phân rã DuPont 5 bước: ROE = TaxBurden * InterestBurden * EBITMargin * AssetTurnover * FinancialLeverage
2. Thuật toán Tarjan kiểm định tính phi chu trình (Acyclic DAG)
3. Phát hiện chu trình đệ quy (Cycle Detection) khi cố tình tiêm phụ thuộc vòng lặp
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
from src.core.factor_dag import FactorDAGEngine

class TestFactorDAGEngine(unittest.TestCase):

    def setUp(self):
        self.dag = FactorDAGEngine()

    def test_dupont_5_tier_computation(self):
        """Kiểm tra công thức phân rã DuPont 5 bước."""
        fin = {
            "net_profit": 6800.0,
            "ebt": 8100.0,
            "ebit": 9800.0,
            "revenue": 118953.0,
            "total_assets": 187783.0,
            "equity": 102540.0
        }
        res = self.dag.compute_dupont_5_tier(fin)

        self.assertTrue(res["is_acyclic_dag"])
        self.assertEqual(len(res["cycles_detected"]), 0)

        # Tính độc lập để kiểm chứng
        tax_burden = 6800.0 / 8100.0
        interest_burden = 8100.0 / 9800.0
        ebit_margin = 9800.0 / 118953.0
        asset_turnover = 118953.0 / 187783.0
        financial_leverage = 187783.0 / 102540.0

        expected_roe = tax_burden * interest_burden * ebit_margin * asset_turnover * financial_leverage
        self.assertAlmostEqual(res["computed_roe"], expected_roe, places=3)
        self.assertAlmostEqual(res["computed_roe"], 6800.0 / 102540.0, places=3)

    def test_tarjan_cycle_detection(self):
        """Kiểm tra thuật toán Tarjan khi có chu trình đệ quy A -> B -> C -> A."""
        engine = FactorDAGEngine()
        # Thêm 3 nút phụ thuộc vòng tròn
        engine.add_factor("FactorA", 1.0, dependencies=["FactorB"])
        engine.add_factor("FactorB", 2.0, dependencies=["FactorC"])
        engine.add_factor("FactorC", 3.0, dependencies=["FactorA"])  # Chu trình!

        is_dag, cycles = engine.verify_acyclic()
        self.assertFalse(is_dag)
        self.assertGreater(len(cycles), 0)
        # Các nút trong chu trình phải chứa A, B, C
        scc_nodes = set(cycles[0])
        self.assertEqual(scc_nodes, {"FactorA", "FactorB", "FactorC"})

    def test_tarjan_self_loop_detection(self):
        """Kiểm tra thuật toán Tarjan phát hiện chu trình tự phụ thuộc (self-loop: A -> A)."""
        engine = FactorDAGEngine()
        engine.add_factor("SelfFactor", 1.0, dependencies=["SelfFactor"])

        is_dag, cycles = engine.verify_acyclic()
        self.assertFalse(is_dag, "Lỗi: Đồ thị chứa self-loop nhưng verify_acyclic vẫn báo là DAG!")
        self.assertEqual(len(cycles), 1)
        self.assertEqual(cycles[0], ["SelfFactor"])

if __name__ == "__main__":
    unittest.main()
