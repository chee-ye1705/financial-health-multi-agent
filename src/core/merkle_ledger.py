# -*- coding: utf-8 -*-
"""
src/core/merkle_ledger.py - Sổ Cái Bất Biến Merkle DAG Ledger (Cổng Thẩm Định G8)
Niêm phong mật mã hóa 64-hex toàn bộ quy trình tính toán, đối kháng và phán quyết tài chính.
Bảo đảm tính giải trình, minh bạch tuyệt đối và khả năng phát hiện gian lận tamper-proof.
"""

import hashlib
import json
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Tuple

@dataclass
class MerkleNode:
    """Nút giao dịch trong cây Merkle DAG biểu diễn một mắt xích thẩm định tài chính."""
    node_id: str
    step_name: str
    engine_source: str           # "DATA_INGESTION", "G1_NORMALIZER", "FACTOR_DAG", "DISTRESS_MODEL", "FORENSIC_MODEL", "VALUATION_MODEL", "ALPHA_PROVER", "OMEGA_REFUTER", "COURT_ARBITER"
    timestamp: float
    parent_hashes: List[str]
    payload_summary: Dict[str, Any]
    current_hash: str = ""

    def calculate_hash(self) -> str:
        # Chuẩn hóa payload_summary thành dạng có thể serialize JSON
        content = {
            "node_id": self.node_id,
            "step_name": self.step_name,
            "engine_source": self.engine_source,
            "timestamp": round(self.timestamp, 3),
            "parent_hashes": sorted(self.parent_hashes),
            "payload_summary": self._sanitize_payload(self.payload_summary)
        }
        serialized = json.dumps(content, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    def seal(self):
        self.current_hash = self.calculate_hash()

    def _sanitize_payload(self, obj: Any) -> Any:
        if isinstance(obj, dict):
            return {str(k): self._sanitize_payload(v) for k, v in obj.items()}
        elif isinstance(obj, (list, tuple)):
            return [self._sanitize_payload(x) for x in obj]
        elif isinstance(obj, (int, float, str, bool)) or obj is None:
            return obj
        else:
            return str(obj)

class MerkleAuditLedger:
    """Sổ cái kiểm toán Merkle DAG bảo đảm tính toàn vẹn và giải trình của AI."""

    def __init__(self, asset_ticker: str = "GENERIC_CORP"):
        self.asset_ticker = asset_ticker.upper().strip()
        self.nodes: List[MerkleNode] = []
        self.node_map: Dict[str, MerkleNode] = {}
        self.root_hash: str = ""

    def append_record(
        self,
        step_name: str,
        engine_source: str,
        payload: Dict[str, Any],
        parents: Optional[List[str]] = None
    ) -> MerkleNode:
        """Thêm một mắt xích nhận thức vào sổ cái Merkle."""
        node_id = f"BLOCK_{len(self.nodes):04d}_{step_name}"
        parent_hashes = []
        if parents:
            parent_hashes = [p for p in parents if p]
        elif self.nodes:
            parent_hashes = [self.nodes[-1].current_hash]

        node = MerkleNode(
            node_id=node_id,
            step_name=step_name,
            engine_source=engine_source,
            timestamp=time.time(),
            parent_hashes=parent_hashes,
            payload_summary=payload
        )
        node.seal()
        self.nodes.append(node)
        self.node_map[node.node_id] = node
        self._update_root_hash()
        return node

    def _update_root_hash(self):
        if not self.nodes:
            self.root_hash = ""
            return
        combined_hashes = "".join(node.current_hash for node in self.nodes)
        self.root_hash = hashlib.sha256(combined_hashes.encode("utf-8")).hexdigest()

    def verify_integrity(self) -> Tuple[bool, List[str]]:
        """Kiểm định tính toàn vẹn của toàn bộ chuỗi khối Merkle DAG."""
        violations = []
        for idx, node in enumerate(self.nodes):
            expected_hash = node.calculate_hash()
            if node.current_hash != expected_hash:
                violations.append(
                    f"Nút {node.node_id} bị sửa đổi! Hash lưu: {node.current_hash}, Hash tính lại: {expected_hash}"
                )
            if idx > 0 and node.parent_hashes:
                for p_hash in node.parent_hashes:
                    if not any(n.current_hash == p_hash for n in self.nodes[:idx]):
                        violations.append(f"Nút {node.node_id} trỏ tới parent_hash không hợp lệ: {p_hash}")

        is_valid = (len(violations) == 0) and (len(self.root_hash) == 64)
        return is_valid, violations

    def export_ledger_json(self) -> str:
        data = {
            "asset_ticker": self.asset_ticker,
            "root_hash": self.root_hash,
            "total_nodes": len(self.nodes),
            "ledger_verified": self.verify_integrity()[0],
            "chain": [asdict(n) for n in self.nodes]
        }
        return json.dumps(data, indent=2, ensure_ascii=False)
