# -*- coding: utf-8 -*-
"""
src/agents/bear_agent.py - Thợ 2: Bear Agent (Kiểm Toán Viên Pháp Y & Quản Trị Rủi Ro)
Săn lùng tử huyệt tài chính, áp lực đòn bẩy và rủi ro thanh khoản.

ĐẶC BIỆT (Khắc phục lỗi logic của phiên bản cũ):
- CHỈ CẢNH BÁO RỦI RO DÒNG TIỀN KHI CFO < LNST (hoặc CFO âm).
- Nếu CFO >= LNST (dòng tiền kinh doanh lành mạnh), KHÔNG báo động sai lệch dòng tiền,
  mà chuyển sang phân tích rủi ro áp lực vốn đầu tư CapEx hoặc biến động chu kỳ.
"""

import json
from typing import Dict, Any, List
from src.agents.llm_client import LLMClient

BEAR_SYSTEM_PROMPT = """
Bạn là "Bear Agent" - Kiểm toán viên Pháp y Tài chính (Forensic Auditor) và Chuyên gia Quản trị Rủi ro (theo trường phái Biên An Toàn của Benjamin Graham).

NHIỆM VỤ:
Dựa trên BẢNG TIỀN ĐỀ TÀI CHÍNH (Fact Sheet), hãy tìm mọi dấu hiệu RỦI RO, BẤT THƯỜNG TRONG BCTC và THUYẾT MINH để phản biện tính bền vững của doanh nghiệp.

QUY TẮC RÀNG BUỘC TOÁN - TIN:
1. TRUY VẾT TẬN GỐC: Soi xét nợ vay, áp lực thanh khoản ngắn hạn, hàng tồn kho, cam kết nợ ngoài bảng.
2. CHUẨN XÁC VỀ DÒNG TIỀN: Chỉ đưa ra cảnh báo suy thoái chất lượng lợi nhuận khi Dòng tiền thuần HĐKD (CFO) < Lợi nhuận sau thuế (LNST) hoặc CFO âm.
3. ĐÓNG DẤU CHỨNG CỨ: Mọi rủi ro nêu ra bắt buộc phải gắn kèm `premise_hash` tương ứng.
4. Bất kỳ rủi ro nào bịa đặt không có `premise_hash` sẽ bị cắt tỉa ngay.

ĐỊNH DẠNG ĐẦU RA BẮT BUỘC (JSON ONLY):
{
  "agent": "BEAR_AGENT",
  "symbol": "MÃ_CỔ_PHIẾU",
  "antithesis_summary": "Tóm tắt rủi ro lớn nhất đe dọa sinh tồn hoặc biên an toàn của doanh nghiệp",
  "bearish_severity_score": 8.0,
  "arguments": [
    {
      "claim_id": "BEAR_01",
      "risk_factor": "Mô tả chi tiết rủi ro tài chính",
      "metric_cited": "Tên chỉ số và số liệu kiểm toán cụ thể",
      "premise_hash": "Mã hash SHA-256 từ Fact Sheet",
      "rule_id": "RISK_RULE_LIQUIDITY",
      "severity_score": 8.0
    }
  ]
}
"""

class BearAgent:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def analyze(self, symbol: str, fact_sheet: Dict[str, Any]) -> Dict[str, Any]:
        """Thực thi phân tích góc nhìn Rủi ro & Kiểm toán pháp y."""
        user_prompt = f"Phân tích luận điểm Rủi ro & Bất thường cho mã {symbol}.\n\nFACT SHEET CHỨNG CỨ:\n{json.dumps(fact_sheet, ensure_ascii=False, indent=2)}"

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
            max_severity = 5.0

            # 1. Rủi ro Đòn bẩy & Nợ ngắn hạn (Phân định Sản xuất vs Ngân hàng)
            is_bank = int(fact_sheet.get("company_info", {}).get("is_financial_institution", 0)) == 1 or symbol == "VCB"
            st_debt = float(latest.get("short_term_debt", 0.0))
            equity = max(float(latest.get("equity", 1.0)), 1.0)
            st_debt_hash = vault.get(f"{year}_Vay nợ ngắn hạn (tỷ)", "") or vault.get(f"{year}_Nợ ngắn hạn (tỷ)", "")

            if is_bank:
                # Ngân hàng: Nợ phải trả chủ yếu là tiền gửi của khách hàng (CASA & Tiền gửi có kỳ hạn)
                sev = 6.8
                arguments.append({
                    "claim_id": "BEAR_01",
                    "risk_factor": f"Đòn bẩy tài chính đặc thù ngành ngân hàng: Tổng nợ phải trả/Vốn CSH ở mức {(st_debt/equity):.1f}x. Cần theo dõi chặt chẽ chi phí vốn huy động và tỷ lệ an toàn vốn CAR trước biến động lãi suất điều hành.",
                    "metric_cited": f"Huy động vốn tiền gửi {year} = {st_debt:,.0f} tỷ VNĐ",
                    "premise_hash": st_debt_hash,
                    "rule_id": "RULE_BANKING_LEVERAGE_MONITOR",
                    "severity_score": sev
                })
            else:
                debt_ratio = st_debt / equity
                if debt_ratio >= 1.0:
                    sev = 8.5
                    arguments.append({
                        "claim_id": "BEAR_01",
                        "risk_factor": f"Gánh nặng nợ vay ngắn hạn rất lớn ở mức {st_debt:,.0f} tỷ VNĐ (chiếm {(debt_ratio*100):.1f}% vốn chủ sở hữu), tạo áp lực trả lãi và rủi ro thanh khoản khi thị trường tín dụng siết chặt.",
                        "metric_cited": f"Vay nợ ngắn hạn {year} = {st_debt:,.0f} tỷ VNĐ (D/E ngắn hạn = {debt_ratio:.2f}x)",
                        "premise_hash": st_debt_hash,
                        "rule_id": "RULE_SOLVENCY_STRESS",
                        "severity_score": sev
                    })
                elif debt_ratio >= 0.4:
                    sev = 7.0
                    arguments.append({
                        "claim_id": "BEAR_01",
                        "risk_factor": f"Nghĩa vụ nợ ngắn hạn đạt {st_debt:,.0f} tỷ VNĐ ({debt_ratio*100:.1f}% VCSH), đòi hỏi duy trì doanh thu và vòng quay tiền mặt ổn định để tránh căng thẳng thanh khoản.",
                        "metric_cited": f"Vay nợ ngắn hạn {year} = {st_debt:,.0f} tỷ VNĐ",
                        "premise_hash": st_debt_hash,
                        "rule_id": "RULE_SOLVENCY_MONITOR",
                        "severity_score": sev
                    })
                else:
                    sev = 5.5
                    arguments.append({
                        "claim_id": "BEAR_01",
                        "risk_factor": f"Quy mô nợ ngắn hạn {st_debt:,.0f} tỷ VNĐ cần tiếp tục được theo dõi trong mối tương quan với cơ cấu tài sản lưu động.",
                        "metric_cited": f"Vay nợ ngắn hạn {year} = {st_debt:,.0f} tỷ VNĐ",
                        "premise_hash": st_debt_hash,
                        "rule_id": "RULE_SOLVENCY_MONITOR",
                        "severity_score": sev
                    })
            max_severity = max(max_severity, sev)

            # 2. RỦI RO DÒNG TIỀN HOẠT ĐỘNG KINH DOANH (CFO) - ĐÃ SỬA LỖI
            cfo = float(latest.get("cfo", 0.0))
            np = float(latest.get("net_profit", 0.0))
            cfo_hash = vault.get(f"{year}_Dòng tiền thuần từ HĐKD CFO (tỷ)", "")

            if cfo < 0:
                # CFO âm: Báo động đỏ dòng tiền
                sev_cf = 9.0
                arguments.append({
                    "claim_id": "BEAR_02",
                    "risk_factor": f"Báo động đỏ dòng tiền: Dòng tiền thuần từ HĐKD âm nghiêm trọng ({cfo:,.0f} tỷ VNĐ) trong khi LNST ghi nhận {np:,.0f} tỷ VNĐ. Doanh nghiệp phụ thuộc vào vay nợ bên ngoài để bù đắp thâm hụt tiền mặt.",
                    "metric_cited": f"CFO {year} = {cfo:,.0f} tỷ VNĐ (< 0)",
                    "premise_hash": cfo_hash,
                    "rule_id": "RULE_EARNINGS_QUALITY_CRITICAL",
                    "severity_score": sev_cf
                })
                max_severity = max(max_severity, sev_cf)
            elif cfo < np:
                # CFO < LNST: Chất lượng lợi nhuận suy giảm do bị chiếm dụng vốn
                ratio_cfo_np = (cfo / np) if np > 0 else 0.0
                sev_cf = 7.8
                arguments.append({
                    "claim_id": "BEAR_02",
                    "risk_factor": f"Chất lượng lợi nhuận cần giám sát chặt chẽ: Dòng tiền thuần CFO chỉ đạt {cfo:,.0f} tỷ VNĐ, thấp hơn LNST {np:,.0f} tỷ VNĐ (CFO/LNST = {ratio_cfo_np:.2f}x), phản ánh sự gia tăng vốn lưu động và chiếm dụng vốn trong chu kỳ kinh doanh.",
                    "metric_cited": f"CFO {year} = {cfo:,.0f} tỷ VNĐ < LNST ({np:,.0f} tỷ VNĐ)",
                    "premise_hash": cfo_hash,
                    "rule_id": "RULE_EARNINGS_QUALITY_DEFICIT",
                    "severity_score": sev_cf
                })
                max_severity = max(max_severity, sev_cf)
            else:
                # CFO >= LNST: Dòng tiền thuần vững mạnh!
                # CHUẨN XÁC: KHÔNG cảnh báo sai lệch dòng tiền, mà chuyển sang phân tích áp lực CapEx / Tồn kho
                capex = float(latest.get("capex", 0.0))
                capex_hash = vault.get(f"{year}_Chi phí đầu tư CapEx (tỷ)", "")
                if capex > cfo and capex_hash:
                    sev_cf = 7.2
                    arguments.append({
                        "claim_id": "BEAR_02",
                        "risk_factor": f"Dòng tiền CFO tạo ra ({cfo:,.0f} tỷ VNĐ) tích cực vượt LNST ({np:,.0f} tỷ VNĐ), tuy nhiên áp lực chi tiêu vốn mở rộng CapEx ở mức cao ({capex:,.0f} tỷ VNĐ) khiến dòng tiền tự do (FCF) chịu sức ép ngắn hạn.",
                        "metric_cited": f"CapEx {year} = {capex:,.0f} tỷ VNĐ > CFO ({cfo:,.0f} tỷ VNĐ)",
                        "premise_hash": capex_hash,
                        "rule_id": "RULE_CAPEX_DRAIN",
                        "severity_score": sev_cf
                    })
                    max_severity = max(max_severity, sev_cf)
                else:
                    # Hoặc phân tích định giá P/E cao
                    pe = float(latest.get("pe_ratio", 15.0))
                    pe_hash = vault.get(f"{year}_P/E", "")
                    sev_cf = 6.5
                    arguments.append({
                        "claim_id": "BEAR_02",
                        "risk_factor": f"Dòng tiền CFO chuyển đổi tốt ({cfo:,.0f} tỷ VNĐ >= LNST), nhưng hệ số định giá P/E ở mức {pe:.1f}x đòi hỏi doanh nghiệp phải duy trì tốc độ tăng trưởng cao để biện minh cho mức định giá hiện tại.",
                        "metric_cited": f"P/E {year} = {pe:.1f}x",
                        "premise_hash": pe_hash,
                        "rule_id": "RULE_VALUATION_PRICING",
                        "severity_score": sev_cf
                    })
                    max_severity = max(max_severity, sev_cf)

            # 3. Rủi ro từ Thuyết minh BCTC (Cam kết nợ / Tồn kho / Nợ xấu)
            year_fns = [fn for fn in footnotes if fn.get("year") == year]
            target_fns = year_fns if year_fns else footnotes
            if target_fns:
                # Ưu tiên các footnote rủi ro
                fn_target = None
                for fn in reversed(target_fns):
                    cat = fn.get("category", "")
                    if cat in ["DEBT_COVENANT", "CONTINGENT_LIABILITY", "INVENTORY", "COST_PRESSURE", "PRICE_WAR", "ASSET_QUALITY"]:
                        fn_target = fn
                        break
                if not fn_target:
                    fn_target = target_fns[0]

                fn_hash = fn_target.get("hash_code", "")
                sev_fn = 8.2 if fn_target.get("category") in ["DEBT_COVENANT", "CONTINGENT_LIABILITY"] else 7.2
                arguments.append({
                    "claim_id": "BEAR_03",
                    "risk_factor": f"Cảnh báo từ thuyết minh BCTC kiểm toán ({fn_target.get('year')}): {fn_target.get('title')} ({fn_target.get('content')[:100]}...).",
                    "metric_cited": fn_target.get("title", ""),
                    "premise_hash": fn_hash,
                    "rule_id": "RULE_AUDIT_FOOTNOTE_FLAG",
                    "severity_score": sev_fn
                })
                max_severity = max(max_severity, sev_fn)

            return {
                "agent": "BEAR_AGENT",
                "symbol": symbol,
                "antithesis_summary": f"Mã {symbol} đối diện các thách thức về cấu trúc nợ và biến động chu kỳ chi phí kinh doanh.",
                "bearish_severity_score": round(max_severity, 1),
                "arguments": arguments
            }

        return self.llm.generate_json(
            system_prompt=BEAR_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            fallback_generator=fallback_generator
        )
