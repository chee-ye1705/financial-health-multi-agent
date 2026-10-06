# -*- coding: utf-8 -*-
"""
tests/test_crypto_merkle.py - Kiểm Thử Mật Mã Kép & Toàn Vẹn Suy Diễn (Dual Cryptography Tests)
Kiểm tra:
1. Tính tất định và bất biến của hàm băm SHA-256 Tiền đề (Premise Hashing)
2. Chuỗi đóng dấu suy diễn deduction_hash A -> B
3. Merkle Pruning Engine: Phát hiện và cắt tỉa 100% luận điểm ảo giác
4. Sổ cái Merkle Audit Ledger G8: Niêm phong 64-hex và khả năng phát hiện sửa đổi (Tamper-proof)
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
from src.crypto.hasher import hash_premise, hash_deduction, compute_merkle_root
from src.crypto.merkle_pruner import MerklePruner
from src.core.merkle_ledger import MerkleAuditLedger

class TestDualCryptographyAndMerkle(unittest.TestCase):

    def setUp(self):
        self.conn = sqlite3.connect(DB_PATH)
        self.pruner = MerklePruner(self.conn)

    def tearDown(self):
        self.conn.close()

    def test_premise_hash_determinism(self):
        """Kiểm tra tính tất định: Cùng tham số thì mã băm SHA-256 phải tuyệt đối giống nhau."""
        h1 = hash_premise("HPG", 2023, "QUANTITATIVE", "Doanh thu thuần (tỷ)", 118953.0)
        h2 = hash_premise("HPG", 2023, "QUANTITATIVE", "Doanh thu thuần (tỷ)", 118953.0)
        self.assertEqual(h1, h2)
        self.assertTrue(h1.startswith("HASH_PREM_"))

        # Khác giá trị phải sinh mã băm khác nhau
        h3 = hash_premise("HPG", 2023, "QUANTITATIVE", "Doanh thu thuần (tỷ)", 118954.0)
        self.assertNotEqual(h1, h3)

    def test_deduction_chain_hashing(self):
        """Kiểm tra đóng dấu băm chuỗi suy diễn A -> B."""
        premise_hash = "HASH_PREM_TEST1234"
        d_hash = hash_deduction([premise_hash], "RULE_GROWTH", "Doanh nghiệp tăng trưởng ổn định")
        self.assertTrue(d_hash.startswith("HASH_DEDUC_"))
        
        # Đổi kết luận -> deduction hash phải đổi
        d_hash2 = hash_deduction([premise_hash], "RULE_GROWTH", "Doanh nghiệp suy thoái")
        self.assertNotEqual(d_hash, d_hash2)

    def test_merkle_pruner_detects_and_prunes_hallucinations(self):
        """
        Kiểm tra thuật toán Merkle Pruning:
        Đưa vào 1 luận cứ có hash thật trong DB và 1 luận cứ ảo giác (fake hash).
        Thuật toán bắt buộc phải:
        - Giữ lại luận cứ thật với trạng thái VERIFIED_VALID
        - Cắt tỉa luận cứ ảo giác với trạng thái PRUNED_HALLUCINATION
        - FAR = 50%, HR = 50%
        """
        cursor = self.conn.cursor()
        cursor.execute("SELECT hash_code FROM knowledge_vault WHERE symbol = 'HPG' LIMIT 1")
        real_hash = cursor.fetchone()[0]

        fake_hash = "HASH_PREM_FAKE_HALLUCINATED_9999"

        claims = [
            {
                "claim_id": "VALID_01",
                "argument": "Doanh thu đạt mức kỷ lục được kiểm toán",
                "premise_hash": real_hash
            },
            {
                "claim_id": "FAKE_02",
                "argument": "AI bịa đặt doanh thu tăng 900%",
                "premise_hash": fake_hash
            }
        ]

        retained, pruned, metrics = self.pruner.audit_and_prune_claims("HPG", claims, agent_type="TEST")

        self.assertEqual(len(retained), 1)
        self.assertEqual(len(pruned), 1)
        self.assertEqual(retained[0]["claim_id"], "VALID_01")
        self.assertEqual(retained[0]["status"], "VERIFIED_VALID")
        self.assertEqual(pruned[0]["claim_id"], "FAKE_02")
        self.assertEqual(pruned[0]["status"], "PRUNED_HALLUCINATION")
        self.assertEqual(metrics["factual_accuracy_rate"], 50.0)
        self.assertEqual(metrics["hallucination_rate"], 50.0)
        self.assertTrue(metrics["merkle_root"].startswith("HASH_DEDUC_") or metrics["merkle_root"].startswith("MRK_"))

    def test_merkle_audit_ledger_tamper_proofing(self):
        """
        Kiểm thử Sổ cái Merkle Ledger G8:
        1. Tạo chuỗi khối hợp lệ, kiểm tra verify_integrity() == True, root_hash có độ dài 64 ký tự hex.
        2. Giả mạo dữ liệu 1 nút trong chuỗi -> verify_integrity() phải trả về False và phát hiện nút bị sửa đổi.
        """
        ledger = MerkleAuditLedger("TEST_CORP")
        n1 = ledger.append_record("INGESTION", "DATA_LOADER", {"revenue": 10000})
        n2 = ledger.append_record("G1_SAT", "G1_NORMALIZER", {"passed": True})
        n3 = ledger.append_record("VALUATION", "DCF_MODEL", {"target": 50.0})

        is_valid, violations = ledger.verify_integrity()
        self.assertTrue(is_valid)
        self.assertEqual(len(violations), 0)
        self.assertEqual(len(ledger.root_hash), 64)

        # Cố tình giả mạo dữ liệu tại n2 (Tampering attack)
        n2.payload_summary["passed"] = False
        is_valid_tampered, violations_tampered = ledger.verify_integrity()
        self.assertFalse(is_valid_tampered)
        self.assertGreater(len(violations_tampered), 0)
        self.assertIn("bị sửa đổi", violations_tampered[0])

if __name__ == "__main__":
    unittest.main()
