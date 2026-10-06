# -*- coding: utf-8 -*-
"""
tests/test_models_prior.py - Kiểm Thử 4 Mô Hình Định Lượng & Truyền Số Liệu t-1 Thật từ CSDL
Kiểm tra:
1. Altman Z-Score & Emerging Market Z''-Score
2. Ohlson O-Score
3. Piotroski F-Score (0-9)
4. Beneish M-Score (8 chỉ số DSRI, GMI, AQI, SGI, DEPI, SGAI, LVGI, TATA)
5. XÁC NHẬN TRIỆT ĐỂ: Truyền số liệu năm t-1 thật từ SQLite, không dùng hệ số nhân 0.95
6. DCF Intrinsic Valuation & Monte Carlo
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
from src.config import DB_PATH
from src.models.financial_ratios import FinancialRatioAnalyzer
from src.models.distress_models import CorporateDistressPredictor
from src.models.forensic_models import ForensicAccountingScanner
from src.models.valuation_models import IntrinsicValuationEngine

class TestQuantitativeModelsAndRealPrior(unittest.TestCase):

    def setUp(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.conn.row_factory = sqlite3.Row

    def tearDown(self):
        self.conn.close()

    def test_forensic_scanner_uses_real_prior_data(self):
        """
        Kiểm định giải pháp khắc phục lỗi của Thầy:
        Truy vấn dữ liệu năm 2023 và năm 2022 thật của HPG từ SQLite.
        Kiểm tra:
        - is_prior_real == True
        - Sales Growth Index (SGI) = Revenue(2023) / Revenue(2022)
          SGI thực = 118,953 / 141,409 = 0.841
          Nếu dùng Thầy (0.95) thì SGI sẽ luôn là 1.053!
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM financial_metrics WHERE symbol = 'HPG' AND year = 2023")
        curr = dict(cursor.fetchone())
        cursor.execute("SELECT * FROM financial_metrics WHERE symbol = 'HPG' AND year = 2022")
        prior = dict(cursor.fetchone())

        forensic = ForensicAccountingScanner.evaluate(curr, prior=prior)
        self.assertTrue(forensic.is_prior_real)

        expected_sgi = round(curr["revenue"] / prior["revenue"], 3)
        self.assertEqual(forensic.beneish_indices["SGI"], expected_sgi)
        self.assertEqual(expected_sgi, 0.841)
        # Chứng minh không phải số giả định 1.053 (1 / 0.95)
        self.assertNotEqual(forensic.beneish_indices["SGI"], round(1.0 / 0.95, 3))

    def test_distress_predictor_vnm_healthy(self):
        """Kiểm tra mô hình kiệt quệ tài chính trên VNM (Cổ phiếu an toàn)."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM financial_metrics WHERE symbol = 'VNM' AND year = 2023")
        curr = dict(cursor.fetchone())

        distress = CorporateDistressPredictor.evaluate(curr)
        self.assertEqual(distress.altman_z_zone, "SAFE")
        self.assertGreater(distress.altman_z, 2.99)
        self.assertFalse(distress.is_distressed)
        self.assertLess(distress.bankruptcy_probability, 10.0)

    def test_distress_predictor_nvl_distress(self):
        """Kiểm tra mô hình kiệt quệ tài chính trên NVL (Cổ phiếu nợ lớn, khó khăn)."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM financial_metrics WHERE symbol = 'NVL' AND year = 2023")
        curr = dict(cursor.fetchone())

        distress = CorporateDistressPredictor.evaluate(curr)
        # NVL có đòn bẩy nợ cao và biên gộp thấp
        self.assertEqual(distress.altman_z_zone, "DISTRESS")
        self.assertLess(distress.altman_z, 1.81)

    def test_valuation_engine_convergence(self):
        """Kiểm tra động cơ định giá DCF và Monte Carlo hội tụ trong dải khả tín."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM financial_metrics WHERE symbol = 'VNM' AND year = 2023")
        curr = dict(cursor.fetchone())

        engine = IntrinsicValuationEngine()
        val = engine.evaluate(curr, market_price=curr["market_price"], beta=curr["beta"])

        self.assertGreater(val.dcf_intrinsic_value, 0.0)
        self.assertGreater(val.blended_target_price, 0.0)
        self.assertLess(val.monte_carlo_p10, val.monte_carlo_p50)
        self.assertLess(val.monte_carlo_p50, val.monte_carlo_p90)
        self.assertGreater(val.wacc, 0.05)

    def test_forensic_scanner_initial_year_no_prior_does_not_flag_manipulator(self):
        """
        Kiểm tra tính an toàn nhận thức:
        Khi đánh giá niên độ đầu tiên không có dữ liệu năm trước t-1 (như HPG 2021),
        hệ thống tuyệt đối KHÔNG ĐƯỢC quy chụp gian lận BCTC (is_manipulator_likely = False).
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM financial_metrics WHERE symbol = 'HPG' AND year = 2021")
        curr_2021 = dict(cursor.fetchone())

        rep = ForensicAccountingScanner.evaluate(curr_2021, prior=None)
        self.assertFalse(rep.is_prior_real)
        self.assertFalse(rep.is_manipulator_likely, "Lỗi: Không có dữ liệu t-1 nhưng vẫn kết luận gian lận!")
        self.assertEqual(rep.piotroski_tier, "HIGH_QUALITY")
        self.assertEqual(rep.piotroski_f_score, 8)

    def test_ohlson_o_score_incorporates_prior_year_parameters(self):
        """
        Kiểm tra mô hình Ohlson O-Score tích hợp tham số chuỗi thời gian (INTWO & CHIN)
        khi có dữ liệu năm trước thật từ SQLite.
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM financial_metrics WHERE symbol = 'HPG' AND year = 2023")
        curr = dict(cursor.fetchone())
        cursor.execute("SELECT * FROM financial_metrics WHERE symbol = 'HPG' AND year = 2022")
        prior = dict(cursor.fetchone())

        distress_with_prior = CorporateDistressPredictor.evaluate(curr, prior=prior)
        distress_no_prior = CorporateDistressPredictor.evaluate(curr, prior=None)

        # Vì LNST 2023 và 2022 khác nhau -> CHIN != 0 -> O-Score có phản ánh động lượng
        self.assertNotEqual(distress_with_prior.ohlson_o_score, distress_no_prior.ohlson_o_score)
        self.assertFalse(distress_with_prior.is_distressed)

if __name__ == "__main__":
    unittest.main()
