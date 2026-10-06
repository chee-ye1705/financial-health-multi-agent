# -*- coding: utf-8 -*-
"""
src/agents/bull_agent.py - Thợ 1: Bull Agent (Kiến Trúc Sư Tăng Trưởng & Con Hào Kinh Tế)
Xây dựng các luận điểm kiến tạo giá trị (Constructive Bullish Theses).
Mọi luận điểm bắt buộc phải đóng dấu mã băm tiền đề (Premise Hash) từ Knowledge Vault.
"""

import json
from typing import Dict, Any, List
from src.agents.llm_client import LLMClient

BULL_SYSTEM_PROMPT = """
Bạn là "Bull Agent" - Chuyên gia cao cấp về Đầu tư Giá trị & Phân tích Tăng trưởng (theo trường phái Warren Buffett và Philip Fisher).

NHIỆM VỤ:
Dựa trên BẢNG TIỀN ĐỀ TÀI CHÍNH (Fact Sheet) được cung cấp, hãy bảo vệ luận điểm TĂNG TRƯỞNG và LỢI THẾ CẠNH TRANH (Economic Moat) của doanh nghiệp.

QUY TẮC RÀNG BUỘC TOÁN - TIN:
1. KHÔNG ĐƯỢC BỊA ĐẶT: Mọi khẳng định phải trích xuất trực tiếp từ Fact Sheet.
2. ĐÓNG DẤU CHỨNG CỨ: Mỗi luận điểm bắt buộc phải đi kèm đúng `premise_hash` của dòng số liệu gốc trong Fact Sheet.
3. Bất kỳ luận điểm nào không có `premise_hash` hợp lệ sẽ bị thuật toán Merkle Pruner cắt tỉa.

ĐỊNH DẠNG ĐẦU RA BẮT BUỘC (JSON ONLY):
{
  "agent": "BULL_AGENT",
  "symbol": "MÃ_CỔ_PHIẾU",
  "thesis_summary": "Tóm tắt luận điểm tăng trưởng cốt lõi",
  "economic_moat_rating": "WIDE" | "NARROW" | "NONE",
  "arguments": [
    {
      "claim_id": "BULL_01",
      "argument": "Nội dung luận cứ tăng trưởng",
      "metric_cited": "Tên chỉ số và giá trị cụ thể",
      "premise_hash": "Mã hash SHA-256 từ Fact Sheet",
      "rule_id": "GROWTH_RULE_MOAT",
      "impact_score": 8.5
    }
  ]
}
"""

class BullAgent:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def analyze(self, symbol: str, fact_sheet: Dict[str, Any]) -> Dict[str, Any]:
        """Thực thi phân tích góc nhìn Tăng trưởng & Con hào kinh tế."""
        user_prompt = f"Phân tích luận điểm Tăng trưởng cho mã {symbol}.\n\nFACT SHEET CHỨNG CỨ:\n{json.dumps(fact_sheet, ensure_ascii=False, indent=2)}"

        def fallback_generator():
            metrics_by_year = fact_sheet.get("financial_records", [])
            target_yr = fact_sheet.get("target_year")
            if target_yr:
                latest = next((r for r in metrics_by_year if r.get("year") == target_yr), (metrics_by_year[-1] if metrics_by_year else {}))
            else:
                latest = metrics_by_year[-1] if metrics_by_year else {}
            vault = fact_sheet.get("vault_premises", {})
            footnotes = fact_sheet.get("footnotes", [])
            year = latest.get("year", 2023)

            arguments = []

            # 1. Luận điểm về Hiệu quả sinh lời (ROE/ROIC) & Khả năng sinh lời
            roe = latest.get("roe", 0.0)
            roic = latest.get("roic", 0.0)
            roe_hash = vault.get(f"{year}_ROE (%)", "")
            
            if roe >= 15.0:
                arguments.append({
                    "claim_id": "BULL_01",
                    "argument": f"Doanh nghiệp sở hữu hiệu quả sinh lời vượt trội với ROE đạt {roe:.1f}% và ROIC đạt {roic:.1f}%, duy trì con hào kinh tế và vị thế cạnh tranh dẫn đầu.",
                    "metric_cited": f"ROE {year} = {roe:.1f}% | ROIC = {roic:.1f}%",
                    "premise_hash": roe_hash,
                    "rule_id": "RULE_CAPITAL_EFFICIENCY",
                    "impact_score": 8.8
                })
                moat_rating = "WIDE"
            elif roe >= 8.0:
                arguments.append({
                    "claim_id": "BULL_01",
                    "argument": f"Hiệu quả sinh lời vốn chủ sở hữu ổn định với ROE đạt {roe:.1f}%, bảo đảm dòng lợi nhuận tích lũy bền vững cho cổ đông.",
                    "metric_cited": f"ROE {year} = {roe:.1f}%",
                    "premise_hash": roe_hash,
                    "rule_id": "RULE_CAPITAL_EFFICIENCY",
                    "impact_score": 7.5
                })
                moat_rating = "NARROW"
            else:
                arguments.append({
                    "claim_id": "BULL_01",
                    "argument": f"Tỷ suất sinh lời ROE ghi nhận {roe:.1f}% trong giai đoạn đáy chu kỳ, mở ra tiềm năng phục hồi mạnh mẽ khi thị trường bước vào pha tăng trưởng mới.",
                    "metric_cited": f"ROE {year} = {roe:.1f}%",
                    "premise_hash": roe_hash,
                    "rule_id": "RULE_CYCLICAL_RECOVERY",
                    "impact_score": 6.5
                })
                moat_rating = "NONE"

            # 2. Luận điểm về Quy mô Doanh thu & Dòng tiền HĐKD
            rev = latest.get("revenue", 0.0)
            rev_hash = vault.get(f"{year}_Doanh thu thuần (tỷ)", "")
            arguments.append({
                "claim_id": "BULL_02",
                "argument": f"Quy mô doanh thu đạt mức ấn tượng {rev:,.0f} tỷ VNĐ, khẳng định vị thế đầu ngành, năng lực chi phối thị trường và lợi thế quy mô đàm phán giá.",
                "metric_cited": f"Doanh thu thuần {year} = {rev:,.0f} tỷ VNĐ",
                "premise_hash": rev_hash,
                "rule_id": "RULE_MARKET_LEADERSHIP",
                "impact_score": 8.2
            })

            # 3. Luận điểm về Động lực tăng trưởng tương lai từ Thuyết minh BCTC
            year_fns = [fn for fn in footnotes if fn.get("year") == year]
            target_fns = year_fns if year_fns else footnotes
            if target_fns:
                fn = target_fns[-1]
                fn_hash = fn.get("hash_code", "")
                arguments.append({
                    "claim_id": "BULL_03",
                    "argument": f"Động lực xúc tác chiến lược: {fn.get('title')} ({fn.get('content')[:100]}...).",
                    "metric_cited": fn.get("title", ""),
                    "premise_hash": fn_hash,
                    "rule_id": "RULE_STRATEGIC_CATALYST",
                    "impact_score": 8.5
                })

            return {
                "agent": "BULL_AGENT",
                "symbol": symbol,
                "thesis_summary": f"Mã {symbol} sở hữu quy mô doanh thu vững chắc {rev:,.0f} tỷ VNĐ và tiềm năng mở rộng thị phần trong trung dài hạn.",
                "economic_moat_rating": moat_rating,
                "arguments": arguments
            }

        return self.llm.generate_json(
            system_prompt=BULL_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            fallback_generator=fallback_generator
        )
