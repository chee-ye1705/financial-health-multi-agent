# -*- coding: utf-8 -*-
"""
src/crypto/hasher.py - Động cơ Băm Mật mã SHA-256 cho Tiền đề và Chuỗi Suy diễn
"""

import hashlib
from typing import List, Any
from src.config import SALT_SECRET

def hash_premise(symbol: str, year: int, category: str, metric_name: str, value: Any) -> str:
    """
    Tạo mã băm bất biến cho Tiền đề số liệu gốc (Premise A).
    H(A) = SHA256(symbol || year || category || metric_name || value || salt)[:16]
    """
    raw_str = f"{symbol.upper()}|{year}|{category.upper()}|{metric_name}|{value}|{SALT_SECRET}"
    digest = hashlib.sha256(raw_str.encode("utf-8")).hexdigest()
    return f"HASH_PREM_{digest[:12].upper()}"

def hash_deduction(parent_hashes: List[str], rule_id: str, conclusion_text: str) -> str:
    """
    Đóng dấu băm suy diễn mật mã từ Tiền đề A sang Kết luận B:
    H(B) = SHA256(Parent_Hashes || rule_id || conclusion_text || salt)[:16]
    """
    sorted_parents = sorted([p.strip() for p in parent_hashes if p])
    payload = f"{'#'.join(sorted_parents)}|RULE:{rule_id}|{conclusion_text.strip()}|{SALT_SECRET}"
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    return f"HASH_DEDUC_{digest[:12].upper()}"

def compute_merkle_root(hashes: List[str]) -> str:
    """
    Tính toán Merkle Root cho một tập hợp các mã băm kết luận được xác thực.
    Nếu danh sách rỗng, trả về 'MERKLE_EMPTY'.
    """
    clean_hashes = [h.strip() for h in hashes if h and h.strip()]
    if not clean_hashes:
        return "MERKLE_EMPTY"
    
    current_layer = sorted(clean_hashes)
    while len(current_layer) > 1:
        next_layer = []
        for i in range(0, len(current_layer), 2):
            left = current_layer[i]
            right = current_layer[i + 1] if i + 1 < len(current_layer) else left
            combined = hashlib.sha256(f"{left}+{right}".encode("utf-8")).hexdigest()
            next_layer.append(f"MRK_{combined[:12].upper()}")
        current_layer = next_layer
    
    return current_layer[0]
