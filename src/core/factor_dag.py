# -*- coding: utf-8 -*-
"""
src/core/factor_dag.py - Đồ thị Nhân tố Tài chính Phi Chu Trình (Factor DAG Engine)
Phân rã DuPont 5 bước kinh điển và thẩm định cấu trúc liên thông phi chu trình qua thuật toán Tarjan (Tarjan Cycle Breaker).
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Set, Tuple

@dataclass
class FactorNode:
    """Nút nhân tố trong mạng đồ thị nhân tố tài chính."""
    name: str
    formula: str
    value: float
    dependencies: List[str] = field(default_factory=list)
    description: str = ""

class FactorDAGEngine:
    """Động cơ tính toán cây nhân tố tài chính và khử chu trình logic."""

    def __init__(self):
        self.nodes: Dict[str, FactorNode] = {}
        self.edges: Dict[str, List[str]] = {}

    def add_factor(
        self,
        name: str,
        value: float,
        formula: str = "",
        dependencies: List[str] = None,
        description: str = ""
    ):
        deps = dependencies or []
        self.nodes[name] = FactorNode(
            name=name,
            formula=formula,
            value=value,
            dependencies=deps,
            description=description
        )
        self.edges[name] = deps

    def verify_acyclic(self) -> Tuple[bool, List[List[str]]]:
        """Thuật toán Tarjan phát hiện thành phần liên thông mạnh (SCC) để phát hiện và khử chu trình."""
        index = 0
        stack: List[str] = []
        indices: Dict[str, int] = {}
        lowlinks: Dict[str, int] = {}
        on_stack: Set[str] = set()
        sccs: List[List[str]] = []

        def strongconnect(v: str):
            nonlocal index
            indices[v] = index
            lowlinks[v] = index
            index += 1
            stack.append(v)
            on_stack.add(v)

            for w in self.edges.get(v, []):
                if w not in self.nodes:
                    continue
                if w not in indices:
                    strongconnect(w)
                    lowlinks[v] = min(lowlinks[v], lowlinks[w])
                elif w in on_stack:
                    lowlinks[v] = min(lowlinks[v], indices[w])

            if lowlinks[v] == indices[v]:
                scc = []
                while True:
                    w = stack.pop()
                    on_stack.remove(w)
                    scc.append(w)
                    if w == v:
                        break
                if len(scc) > 1 or (len(scc) == 1 and scc[0] in self.edges.get(scc[0], [])):
                    sccs.append(scc)

        for node_name in list(self.nodes.keys()):
            if node_name not in indices:
                strongconnect(node_name)

        is_dag = (len(sccs) == 0)
        return is_dag, sccs

    def compute_dupont_5_tier(self, financials: Dict[str, Any]) -> Dict[str, Any]:
        """
        Phân rã DuPont 5 bước kinh điển:
        ROE = Tax Burden x Interest Burden x EBIT Margin x Asset Turnover x Financial Leverage
        """
        net_income = float(financials.get("net_profit", financials.get("net_income", 1.0)))
        ebt = float(financials.get("ebt", net_income * 1.25))
        ebit = float(financials.get("ebit", ebt * 1.15))
        revenue = float(financials.get("revenue", 10.0))
        total_assets = float(financials.get("total_assets", 20.0))
        equity = float(financials.get("equity", financials.get("total_equity", 10.0)))

        # 1. Gánh nặng thuế (Tax Burden = Net Income / EBT)
        tax_burden = (net_income / ebt) if ebt != 0 else 0.80
        # 2. Gánh nặng lãi vay (Interest Burden = EBT / EBIT)
        interest_burden = (ebt / ebit) if ebit != 0 else 0.90
        # 3. Biên lợi nhuận hoạt động (Operating Margin = EBIT / Revenue)
        ebit_margin = (ebit / revenue) if revenue != 0 else 0.15
        # 4. Vòng quay tổng tài sản (Asset Turnover = Revenue / Total Assets)
        asset_turnover = (revenue / total_assets) if total_assets != 0 else 1.0
        # 5. Đòn bẩy tài chính (Financial Leverage = Total Assets / Equity)
        financial_leverage = (total_assets / equity) if equity != 0 else 2.0

        computed_roe = tax_burden * interest_burden * ebit_margin * asset_turnover * financial_leverage

        # Ghi vào đồ thị nhân tố
        self.add_factor("TaxBurden", tax_burden, "NetIncome / EBT", description="Hiệu quả tối ưu hóa thuế")
        self.add_factor("InterestBurden", interest_burden, "EBT / EBIT", description="Khả năng chống đỡ chi phí nợ")
        self.add_factor("EBITMargin", ebit_margin, "EBIT / Revenue", description="Biên hoạt động kinh doanh cốt lõi")
        self.add_factor("AssetTurnover", asset_turnover, "Revenue / Assets", description="Hiệu suất khai thác tài sản")
        self.add_factor("FinancialLeverage", financial_leverage, "Assets / Equity", description="Mức độ dùng đòn bẩy tài chính")
        self.add_factor(
            "ROE_DuPont5",
            computed_roe,
            "TaxBurden * InterestBurden * EBITMargin * AssetTurnover * FinancialLeverage",
            ["TaxBurden", "InterestBurden", "EBITMargin", "AssetTurnover", "FinancialLeverage"],
            description="Tỷ suất sinh lời trên vốn chủ sở hữu phân rã 5 bước"
        )

        is_dag, cycles = self.verify_acyclic()

        return {
            "tax_burden": round(tax_burden, 4),
            "interest_burden": round(interest_burden, 4),
            "ebit_margin": round(ebit_margin, 4),
            "asset_turnover": round(asset_turnover, 4),
            "financial_leverage": round(financial_leverage, 4),
            "computed_roe": round(computed_roe, 4),
            "is_acyclic_dag": is_dag,
            "cycles_detected": cycles,
            "nodes": {k: v.__dict__ for k, v in self.nodes.items()}
        }
