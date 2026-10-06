# -*- coding: utf-8 -*-
"""
main.py - Giao Diện Dòng Lệnh Tương Tác Cấp Cao (KMS Interactive CLI Runner)
Hệ thống Quản trị Tri thức Hỗ trợ Phân tích Đầu tư Chứng khoán (exp_v1)
"""

import sys
import os
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import argparse
import json
from src.pipeline import KMSPipeline
from src.config import DB_PATH

def print_banner():
    banner = """
========================================================================================
   🏛️ HỆ THỐNG QUẢN TRỊ TRI THỨC PHÂN TÍCH ĐẦU TƯ CHỨNG KHOÁN (KMS EXP_V1)
   Kiến Trúc Multi-Agent Đối Kháng & Kiểm Toán Mật Mã Merkle DAG (0 VNĐ)
========================================================================================
"""
    print(banner)

def render_comparison_table(results):
    print("\n" + "=" * 115)
    print("                      BẢNG ĐỐI ĐẦU ĐỊNH LƯỢNG & PHÁN QUYẾT TRỌNG TÀI")
    print("=" * 115)
    header = f"{'MÃ CP':<6} | {'DOANH NGHIỆP':<26} | {'HẠNG SK':<18} | {'ĐIỂM':<5} | {'FAR/HR':<11} | {'KHUYẾN NGHỊ':<16} | {'BIÊN AT':<10} | {'MERKLE G8':<14}"
    print(header)
    print("-" * 115)
    for r in results:
        sym = r["symbol"]
        name = r["company_name"][:25]
        tier = r["arbitration_result"].get("health_tier", "N/A")
        score = r["arbitration_result"].get("composite_health_score", 0.0)
        audit = r["mathematical_audit"]
        far_hr = f"{audit['factual_accuracy_rate_far'][:3]}%/{audit['hallucination_rate_hr'][:3]}%"
        rec = r["arbitration_result"].get("investment_action", "N/A")
        mos = r["valuation_summary"].get("margin_of_safety", 0.0) * 100
        root = r["merkle_root_hash"][:12] + ".."
        print(f"{sym:<6} | {name:<26} | {tier:<18} | {score:<5.1f} | {far_hr:<11} | {rec:<16} | {mos:+8.1f}% | {root:<14}")
    print("=" * 115 + "\n")

def main():
    parser = argparse.ArgumentParser(
        description="Hệ Thống Quản Trị Tri Thức Hỗ Trợ Phân Tích Đầu Tư Chứng Khoán (KMS exp_v1)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ví dụ sử dụng:
  python main.py --symbol HPG
  python main.py --symbol VNM --year 2023 -o report_vnm.json
  python main.py --all --compare
  python main.py --symbols HPG NVL VNM --compare -o comparison_report.json
        """
    )
    parser.add_argument("--symbol", "-s", type=str, default=None, help="Mã cổ phiếu cần phân tích (HPG, NVL, VNM, VCB, MWG)")
    parser.add_argument("--symbols", nargs="+", help="Danh sách mã cổ phiếu cần phân tích")
    parser.add_argument("--all", action="store_true", help="Phân tích toàn bộ 05 mã cổ phiếu trong CSDL")
    parser.add_argument("--year", "-y", type=int, default=2023, help="Niên độ BCTC mục tiêu (Mặc định: 2023)")
    parser.add_argument("--compare", action="store_true", help="Hiển thị bảng so sánh đối kháng toàn diện")
    parser.add_argument("-o", "--output", type=str, default=None, help="Đường dẫn xuất kết quả JSON")

    args = parser.parse_args()
    print_banner()

    pipeline = KMSPipeline(db_path=DB_PATH)

    symbols_to_run = []
    if args.all:
        symbols_to_run = ["HPG", "NVL", "VNM", "VCB", "MWG"]
    elif args.symbols:
        symbols_to_run = [s.upper().strip() for s in args.symbols]
    elif args.symbol:
        symbols_to_run = [args.symbol.upper().strip()]
    else:
        print("[*] Không chỉ định mã cổ phiếu, chạy mặc định với mã HPG niên độ 2023.")
        symbols_to_run = ["HPG"]

    results = []
    for sym in symbols_to_run:
        try:
            res = pipeline.run_analysis(sym, target_year=args.year)
            results.append(res)
        except Exception as e:
            print(f"[!] Lỗi khi phân tích mã {sym}: {e}")

    if (args.compare or len(results) > 1) and len(results) >= 2:
        render_comparison_table(results)

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        # Loại bỏ connection/non-serializable
        serializable_results = []
        for r in results:
            clean_r = {k: v for k, v in r.items() if k != "fact_sheet"}
            serializable_results.append(clean_r)
        
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(serializable_results, f, indent=2, ensure_ascii=False)
        print(f"[V] Đã xuất báo cáo kiểm toán thành công sang: {out_path.resolve()}")

    pipeline.close()

if __name__ == "__main__":
    main()
