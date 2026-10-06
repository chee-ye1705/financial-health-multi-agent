# -*- coding: utf-8 -*-
"""
src/crypto/merkle_pruner.py - Động cơ Cắt Tỉa Cây Suy Diễn Merkle (Merkle Pruning Engine)
Kiểm toán tính toàn vẹn suy diễn:
Mọi suy diễn B bắt buộc phải xuất phát từ tiền đề A đã được kiểm toán băm trong Knowledge Vault.
Luận điểm thiếu mã băm tiền đề hợp lệ sẽ bị cắt tỉa (Pruned Hallucination).
"""

import sqlite3
from typing import List, Dict, Any, Tuple
from src.crypto.hasher import hash_deduction, compute_merkle_root

class MerklePruner:
    """
    Module Kiểm toán Mật mã & Cắt tỉa Cây suy diễn (Merkle Pruning Engine).
    Thực thi nguyên lý Toán - Tin:
    Mọi suy diễn B phải xuất phát từ tập Tiền đề A có trong CSDL Knowledge Vault.
    Nếu không tìm thấy Premise Hash -> Coi là Ảo giác (Hallucination) và Cắt tỉa (Prune).
    """

    def __init__(self, db_conn: sqlite3.Connection):
        self.conn = db_conn

    def get_valid_hashes(self, symbol: str) -> set:
        """Lấy toàn bộ danh sách mã băm tiền đề hợp lệ của mã cổ phiếu từ DB."""
        cursor = self.conn.cursor()
        cursor.execute(
            "SELECT hash_code FROM knowledge_vault WHERE symbol = ?",
            (symbol.upper().strip(),)
        )
        rows = cursor.fetchall()
        return {r[0] for r in rows}

    def audit_and_prune_claims(
        self,
        symbol: str,
        claims: List[Dict[str, Any]],
        agent_type: str
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], Dict[str, Any]]:
        """
        Kiểm toán danh sách luận điểm do Agent sinh ra.
        Trả về: (retained_claims, pruned_claims, metrics)
        """
        valid_db_hashes = self.get_valid_hashes(symbol)
        retained = []
        pruned = []

        for claim in claims:
            premise_hash = claim.get("premise_hash", "").strip()
            statement = (
                claim.get("argument")
                or claim.get("risk_factor")
                or claim.get("statement")
                or ""
            )

            # Kiểm tra xem mã băm tiền đề có tồn tại trong CSDL kiểm toán không
            if premise_hash and premise_hash in valid_db_hashes:
                # Tạo mã băm suy diễn bất biến cho bước chuyển A -> B
                rule_id = claim.get("rule_id", f"{agent_type}_REASONING")
                deduction_hash = hash_deduction(
                    parent_hashes=[premise_hash],
                    rule_id=rule_id,
                    conclusion_text=statement
                )
                
                valid_claim = dict(claim)
                valid_claim["status"] = "VERIFIED_VALID"
                valid_claim["deduction_hash"] = deduction_hash
                retained.append(valid_claim)
            else:
                # Ảo giác hoặc không có nguồn băm hợp lệ -> CẮT TỈA
                invalid_claim = dict(claim)
                invalid_claim["status"] = "PRUNED_HALLUCINATION"
                invalid_claim["prune_reason"] = (
                    f"Premise hash '{premise_hash}' không tồn tại trong CSDL BCTC kiểm toán"
                )
                pruned.append(invalid_claim)

        total = len(claims)
        valid_cnt = len(retained)
        pruned_cnt = len(pruned)

        far = (valid_cnt / total * 100.0) if total > 0 else 100.0
        hr = (pruned_cnt / total * 100.0) if total > 0 else 0.0

        all_deduction_hashes = [c["deduction_hash"] for c in retained]
        merkle_root = compute_merkle_root(all_deduction_hashes)

        metrics = {
            "total_claims": total,
            "valid_claims": valid_cnt,
            "pruned_claims": pruned_cnt,
            "factual_accuracy_rate": round(far, 2),
            "hallucination_rate": round(hr, 2),
            "merkle_root": merkle_root
        }

        return retained, pruned, metrics
