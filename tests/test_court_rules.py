# -*- coding: utf-8 -*-
"""
tests/test_court_rules.py - Kiểm Thử Sửa Lỗi Bear Agent & Chuẩn Hóa Luật Tòa Án Arbiter
Kiểm tra:
1. Sửa lỗi Bear Agent: CHỈ cảnh báo dòng tiền khi CFO < LNST (hoặc CFO âm).
   Khi CFO >= LNST, không đưa ra cảnh báo suy thoái dòng tiền sai lệch.
2. Chuẩn hóa luật Tòa án (Benjamin Graham Margin of Safety):
   Khi Biên an toàn (Margin of Safety) < 0, TUYỆT ĐỐI KHÔNG khuyến nghị MUA (BUY) / MUA MẠNH (STRONG_BUY).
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
from src.config import DB_PATH, RecommendationType, FinancialHealthTier
from src.agents.llm_client import LLMClient
from src.agents.bear_agent import BearAgent
from src.agents.director_agent import DirectorAgent
from src.pipeline import KMSPipeline

class TestCourtRulesAndBearFix(unittest.TestCase):

    def setUp(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.pipeline = KMSPipeline(DB_PATH)
        self.bear_agent = BearAgent(LLMClient())
        self.director_agent = DirectorAgent(LLMClient(), self.conn)

    def tearDown(self):
        self.pipeline.close()
        self.conn.close()

    def test_bear_agent_cfo_greater_than_net_profit(self):
        """
        Kiểm tra sửa lỗi Bear Agent:
        Khi CFO >= LNST (như HPG 2023: CFO=11,260 tỷ > LNST=6,800 tỷ),
        Bear Agent KHÔNG ĐƯỢC phát ra cảnh báo RULE_EARNINGS_QUALITY_DEFICIT hoặc CRITICAL.
        """
        fact_sheet = self.pipeline.extract_fact_sheet("HPG")
        bear_result = self.bear_agent.analyze("HPG", fact_sheet)

        rule_ids = [arg["rule_id"] for arg in bear_result["arguments"]]
        self.assertNotIn(
            "RULE_EARNINGS_QUALITY_DEFICIT",
            rule_ids,
            "Lỗi: CFO > LNST nhưng Bear Agent vẫn cảnh báo thiếu hụt dòng tiền!"
        )
        self.assertNotIn(
            "RULE_EARNINGS_QUALITY_CRITICAL",
            rule_ids,
            "Lỗi: CFO > 0 nhưng Bear Agent vẫn cảnh báo dòng tiền âm!"
        )

    def test_bear_agent_cfo_less_than_net_profit(self):
        """
        Kiểm tra khi CFO < LNST (như HPG 2022: CFO=-1,897 tỷ < LNST=8,444 tỷ),
        Bear Agent PHẢI phát hiện và gắn cờ cảnh báo dòng tiền chính xác.
        """
        # Giả lập fact_sheet năm 2022 của HPG
        fact_sheet = self.pipeline.extract_fact_sheet("HPG")
        # Chọn năm 2022 làm năm gần nhất
        fact_sheet["financial_records"] = [fact_sheet["financial_records"][1]] # 2022

        bear_result = self.bear_agent.analyze("HPG", fact_sheet)
        rule_ids = [arg["rule_id"] for arg in bear_result["arguments"]]
        
        # Vì CFO 2022 là -1,897 < 0 -> phải có RULE_EARNINGS_QUALITY_CRITICAL
        self.assertIn("RULE_EARNINGS_QUALITY_CRITICAL", rule_ids)

    def test_court_never_recommends_buy_when_margin_of_safety_negative(self):
        """
        Kiểm tra luật chuẩn hóa Tòa án (Benjamin Graham):
        Bất kể doanh nghiệp tăng trưởng tốt hay điểm cao thế nào,
        nếu Biên an toàn < 0 (Thị giá cao hơn Giá trị nội tại),
        Tòa án TUYỆT ĐỐI KHÔNG khuyến nghị MUA hoặc MUA MẠNH!
        """
        class MockValuation:
            margin_of_safety = -0.25 # Âm 25% (Đắt hơn giá trị thực)

        class MockDistress:
            is_distressed = False

        class MockForensic:
            is_manipulator_likely = False

        # Giả lập Bull đưa ra luận cứ rất tốt
        mock_bull = {
            "arguments": [
                {
                    "claim_id": "BULL_01",
                    "argument": "Doanh nghiệp tăng trưởng vượt bậc",
                    "premise_hash": list(self.pipeline.extract_fact_sheet("VNM")["vault_premises"].values())[0],
                    "impact_score": 9.5
                }
            ]
        }
        mock_bear = {
            "arguments": [
                {
                    "claim_id": "BEAR_01",
                    "risk_factor": "Biến động chi phí nhẹ",
                    "premise_hash": list(self.pipeline.extract_fact_sheet("VNM")["vault_premises"].values())[1],
                    "severity_score": 5.0
                }
            ]
        }

        judgment = self.director_agent.arbitrate(
            symbol="VNM",
            bull_output=mock_bull,
            bear_output=mock_bear,
            valuation_summary=MockValuation(),
            distress_assessment=MockDistress(),
            forensic_report=MockForensic()
        )

        action = judgment["arbitration_result"]["investment_action"]
        self.assertNotIn(action, ["MUA", "MUA_MANH", "BUY", "STRONG_BUY"])
        self.assertIn(action, [RecommendationType.HOLD.value, RecommendationType.REDUCE.value])

    def test_court_recommends_strong_buy_when_excellent_and_mos_high(self):
        """
        Kiểm tra khi doanh nghiệp hạng xuất sắc và Biên an toàn >= 20%,
        Tòa án khuyến nghị MUA_MANH.
        """
        class MockValuation:
            margin_of_safety = 0.28 # Dương 28%

        class MockDistress:
            is_distressed = False

        class MockForensic:
            is_manipulator_likely = False

        mock_bull = {
            "arguments": [
                {
                    "claim_id": "BULL_01",
                    "argument": "Doanh nghiệp đầu ngành biên lợi nhuận vượt trội",
                    "premise_hash": list(self.pipeline.extract_fact_sheet("VNM")["vault_premises"].values())[0],
                    "impact_score": 9.0
                }
            ]
        }
        mock_bear = {
            "arguments": [
                {
                    "claim_id": "BEAR_01",
                    "risk_factor": "Rủi ro kiểm soát tốt",
                    "premise_hash": list(self.pipeline.extract_fact_sheet("VNM")["vault_premises"].values())[1],
                    "severity_score": 4.0
                }
            ]
        }

        judgment = self.director_agent.arbitrate(
            symbol="VNM",
            bull_output=mock_bull,
            bear_output=mock_bear,
            valuation_summary=MockValuation(),
            distress_assessment=MockDistress(),
            forensic_report=MockForensic()
        )

        action = judgment["arbitration_result"]["investment_action"]
        self.assertEqual(action, RecommendationType.STRONG_BUY.value)

if __name__ == "__main__":
    unittest.main()
