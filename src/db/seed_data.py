# -*- coding: utf-8 -*-
"""
src/db/seed_data.py - Bộ Dữ liệu Kiểm toán 3 năm (2021-2023) cho 05 Mã Cổ phiếu (HPG, NVL, VNM, VCB, MWG)
Tích hợp kiểm tra Cân đối Kế toán Cổng G1 (|Tài sản - (Nợ + Vốn CSH)| <= 2%) trước khi nạp
Đóng dấu băm SHA-256 từng Tiền đề nguyên tử vào Knowledge Vault.
"""

import sys
import os
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import sqlite3
from typing import List, Dict, Any, Tuple
from src.config import DB_PATH, DEFAULT_CONFIG
from src.db.schema import init_database
from src.crypto.hasher import hash_premise

SEED_COMPANIES = [
    ("HPG", "Công ty Cổ phần Tập đoàn Hòa Phát", "Thép & Sản xuất công nghiệp", "Vật liệu cơ bản", "HOSE", 0),
    ("NVL", "Công ty Cổ phần Tập đoàn Đầu tư Địa ốc No Va", "Bất động sản dân cư & du lịch", "Bất động sản", "HOSE", 0),
    ("VNM", "Công ty Cổ phần Sữa Việt Nam (Vinamilk)", "Thực phẩm & Tiêu dùng thiết yếu", "Hàng tiêu dùng", "HOSE", 0),
    ("VCB", "Ngân hàng TMCP Ngoại thương Việt Nam (Vietcombank)", "Ngân hàng thương mại & bán lẻ", "Tài chính - Ngân hàng", "HOSE", 1),
    ("MWG", "Công ty Cổ phần Đầu tư Thế Giới Di Động", "Bán lẻ thiết bị công nghệ & bách hóa", "Bán lẻ tiêu dùng", "HOSE", 0),
]

# Dữ liệu tài chính 3 năm (2021-2023)
# Định dạng: (symbol, year, revenue, cogs, gross_profit, ebit, interest_expense, ebt, net_profit,
#            cfo, capex, free_cash_flow, total_assets, current_assets, cash_and_equivalents,
#            accounts_receivable, inventory, total_liabilities, current_liabilities, short_term_debt,
#            long_term_debt, total_debt, equity, retained_earnings, shares_outstanding, market_price, beta,
#            roe, roic, pe_ratio, pb_ratio)

SEED_FINANCIALS: List[Dict[str, Any]] = [
    # =========================================================================
    # 1. HPG (Hòa Phát) - Thép & Sản xuất công nghiệp
    # =========================================================================
    {
        "symbol": "HPG", "year": 2021,
        "revenue": 149679.0, "cogs": 108390.0, "gross_profit": 41289.0, "ebit": 40500.0,
        "interest_expense": 2525.0, "ebt": 38200.0, "net_profit": 34521.0,
        "cfo": 13745.0, "capex": 12500.0, "free_cash_flow": 1245.0,
        "total_assets": 178236.0, "current_assets": 94142.0, "cash_and_equivalents": 22471.0,
        "accounts_receivable": 8700.0, "inventory": 42371.0,
        "total_liabilities": 87455.0, "current_liabilities": 60718.0, "short_term_debt": 43748.0,
        "long_term_debt": 15707.0, "total_debt": 59455.0, "equity": 90781.0, "retained_earnings": 40200.0,
        "shares_outstanding": 4472.92, "market_price": 35.0, "beta": 1.25,
        "roe": 38.0, "roic": 24.5, "pe_ratio": 7.8, "pb_ratio": 2.5
    },
    {
        "symbol": "HPG", "year": 2022,
        "revenue": 141409.0, "cogs": 124610.0, "gross_profit": 16799.0, "ebit": 11200.0,
        "interest_expense": 3084.0, "ebt": 9600.0, "net_profit": 8444.0,
        "cfo": -1897.0, "capex": 14200.0, "free_cash_flow": -16097.0,
        "total_assets": 170336.0, "current_assets": 79200.0, "cash_and_equivalents": 18200.0,
        "accounts_receivable": 7500.0, "inventory": 34500.0,
        "total_liabilities": 74224.0, "current_liabilities": 57889.0, "short_term_debt": 46749.0,
        "long_term_debt": 11475.0, "total_debt": 58224.0, "equity": 96112.0, "retained_earnings": 34800.0,
        "shares_outstanding": 5814.78, "market_price": 18.0, "beta": 1.35,
        "roe": 8.8, "roic": 6.2, "pe_ratio": 14.2, "pb_ratio": 1.2
    },
    {
        "symbol": "HPG", "year": 2023,
        "revenue": 118953.0, "cogs": 106000.0, "gross_profit": 12953.0, "ebit": 9800.0,
        "interest_expense": 2400.0, "ebt": 8100.0, "net_profit": 6800.0,
        "cfo": 11260.0, "capex": 16500.0, "free_cash_flow": -5240.0,
        "total_assets": 187783.0, "current_assets": 84500.0, "cash_and_equivalents": 22100.0,
        "accounts_receivable": 8200.0, "inventory": 34500.0,
        "total_liabilities": 85243.0, "current_liabilities": 62500.0, "short_term_debt": 52360.0,
        "long_term_debt": 11883.0, "total_debt": 64243.0, "equity": 102540.0, "retained_earnings": 38500.0,
        "shares_outstanding": 5814.78, "market_price": 27.5, "beta": 1.30,
        "roe": 6.6, "roic": 5.1, "pe_ratio": 19.5, "pb_ratio": 1.3
    },

    # =========================================================================
    # 2. NVL (Novaland) - Bất động sản
    # =========================================================================
    {
        "symbol": "NVL", "year": 2021,
        "revenue": 14903.0, "cogs": 9200.0, "gross_profit": 5703.0, "ebit": 5100.0,
        "interest_expense": 1850.0, "ebt": 4200.0, "net_profit": 3455.0,
        "cfo": -12540.0, "capex": 1500.0, "free_cash_flow": -14040.0,
        "total_assets": 201834.0, "current_assets": 160000.0, "cash_and_equivalents": 8600.0,
        "accounts_receivable": 38000.0, "inventory": 110000.0,
        "total_liabilities": 160654.0, "current_liabilities": 60512.0, "short_term_debt": 19500.0,
        "long_term_debt": 41000.0, "total_debt": 60500.0, "equity": 41180.0, "retained_earnings": 12500.0,
        "shares_outstanding": 1930.0, "market_price": 85.0, "beta": 1.45,
        "roe": 8.4, "roic": 3.2, "pe_ratio": 22.0, "pb_ratio": 3.1
    },
    {
        "symbol": "NVL", "year": 2022,
        "revenue": 11135.0, "cogs": 7200.0, "gross_profit": 3935.0, "ebit": 3500.0,
        "interest_expense": 2350.0, "ebt": 2650.0, "net_profit": 2181.0,
        "cfo": -3260.0, "capex": 1200.0, "free_cash_flow": -4460.0,
        "total_assets": 257365.0, "current_assets": 210000.0, "cash_and_equivalents": 6800.0,
        "accounts_receivable": 52000.0, "inventory": 135000.0,
        "total_liabilities": 212495.0, "current_liabilities": 89740.0, "short_term_debt": 29200.0,
        "long_term_debt": 35670.0, "total_debt": 64870.0, "equity": 44870.0, "retained_earnings": 13800.0,
        "shares_outstanding": 1950.0, "market_price": 14.0, "beta": 1.85,
        "roe": 4.9, "roic": 1.8, "pe_ratio": 18.5, "pb_ratio": 0.8
    },
    {
        "symbol": "NVL", "year": 2023,
        "revenue": 4759.0, "cogs": 3500.0, "gross_profit": 1259.0, "ebit": 1200.0,
        "interest_expense": 2100.0, "ebt": 820.0, "net_profit": 677.0,
        "cfo": 340.0, "capex": 500.0, "free_cash_flow": -160.0,
        "total_assets": 241376.0, "current_assets": 195000.0, "cash_and_equivalents": 3400.0,
        "accounts_receivable": 48000.0, "inventory": 138000.0,
        "total_liabilities": 196076.0, "current_liabilities": 94210.0, "short_term_debt": 30500.0,
        "long_term_debt": 26620.0, "total_debt": 57120.0, "equity": 45300.0, "retained_earnings": 14200.0,
        "shares_outstanding": 1950.0, "market_price": 16.5, "beta": 1.70,
        "roe": 1.5, "roic": 0.6, "pe_ratio": 35.0, "pb_ratio": 0.6
    },

    # =========================================================================
    # 3. VNM (Vinamilk) - Hàng tiêu dùng & Sữa
    # =========================================================================
    {
        "symbol": "VNM", "year": 2021,
        "revenue": 60919.0, "cogs": 34650.0, "gross_profit": 26269.0, "ebit": 13200.0,
        "interest_expense": 320.0, "ebt": 12900.0, "net_profit": 10633.0,
        "cfo": 8760.0, "capex": 2100.0, "free_cash_flow": 6660.0,
        "total_assets": 53332.0, "current_assets": 36100.0, "cash_and_equivalents": 23400.0,
        "accounts_receivable": 5800.0, "inventory": 6700.0,
        "total_liabilities": 17450.0, "current_liabilities": 15630.0, "short_term_debt": 9400.0,
        "long_term_debt": 1820.0, "total_debt": 11220.0, "equity": 35882.0, "retained_earnings": 7800.0,
        "shares_outstanding": 2089.95, "market_price": 84.0, "beta": 0.65,
        "roe": 29.6, "roic": 23.4, "pe_ratio": 18.2, "pb_ratio": 4.8
    },
    {
        "symbol": "VNM", "year": 2022,
        "revenue": 59925.0, "cogs": 36000.0, "gross_profit": 23925.0, "ebit": 10800.0,
        "interest_expense": 410.0, "ebt": 10500.0, "net_profit": 8516.0,
        "cfo": 8620.0, "capex": 1900.0, "free_cash_flow": 6720.0,
        "total_assets": 48482.0, "current_assets": 32000.0, "cash_and_equivalents": 19800.0,
        "accounts_receivable": 5900.0, "inventory": 5500.0,
        "total_liabilities": 17460.0, "current_liabilities": 15120.0, "short_term_debt": 10200.0,
        "long_term_debt": 2340.0, "total_debt": 12540.0, "equity": 31022.0, "retained_earnings": 6900.0,
        "shares_outstanding": 2089.95, "market_price": 76.0, "beta": 0.70,
        "roe": 27.5, "roic": 21.8, "pe_ratio": 17.5, "pb_ratio": 4.5
    },
    {
        "symbol": "VNM", "year": 2023,
        "revenue": 60369.0, "cogs": 35800.0, "gross_profit": 24569.0, "ebit": 11500.0,
        "interest_expense": 380.0, "ebt": 11200.0, "net_profit": 9019.0,
        "cfo": 9150.0, "capex": 1750.0, "free_cash_flow": 7400.0,
        "total_assets": 52830.0, "current_assets": 35500.0, "cash_and_equivalents": 23100.0,
        "accounts_receivable": 6200.0, "inventory": 5900.0,
        "total_liabilities": 19150.0, "current_liabilities": 17050.0, "short_term_debt": 11500.0,
        "long_term_debt": 2100.0, "total_debt": 13600.0, "equity": 33680.0, "retained_earnings": 8200.0,
        "shares_outstanding": 2089.95, "market_price": 67.5, "beta": 0.68,
        "roe": 26.8, "roic": 21.2, "pe_ratio": 16.8, "pb_ratio": 4.2
    },

    # =========================================================================
    # 4. VCB (Vietcombank) - Ngân hàng TMCP Ngoại thương Việt Nam
    # Lưu ý: CĐKT Ngân hàng chuẩn: Tổng Tài sản = Nợ phải trả (Tiền gửi KH + Giấy tờ có giá + Vay NHNN) + Vốn CSH
    # =========================================================================
    {
        "symbol": "VCB", "year": 2021,
        "revenue": 46200.0, "cogs": 18200.0, "gross_profit": 28000.0, "ebit": 27500.0,
        "interest_expense": 2400.0, "ebt": 27389.0, "net_profit": 21940.0,
        "cfo": 15200.0, "capex": 1800.0, "free_cash_flow": 13400.0,
        "total_assets": 1414678.0, "current_assets": 520000.0, "cash_and_equivalents": 285000.0,
        "accounts_receivable": 42000.0, "inventory": 0.0,
        "total_liabilities": 1304380.0, "current_liabilities": 1100000.0, "short_term_debt": 1135000.0,
        "long_term_debt": 140000.0, "total_debt": 1275000.0, "equity": 110298.0, "retained_earnings": 45000.0,
        "shares_outstanding": 3708.88, "market_price": 78.0, "beta": 0.95,
        "roe": 21.1, "roic": 15.6, "pe_ratio": 17.5, "pb_ratio": 3.2
    },
    {
        "symbol": "VCB", "year": 2022,
        "revenue": 53500.0, "cogs": 20500.0, "gross_profit": 33000.0, "ebit": 37500.0,
        "interest_expense": 3100.0, "ebt": 37368.0, "net_profit": 29900.0,
        "cfo": 18400.0, "capex": 2100.0, "free_cash_flow": 16300.0,
        "total_assets": 1814028.0, "current_assets": 680000.0, "cash_and_equivalents": 340000.0,
        "accounts_receivable": 48000.0, "inventory": 0.0,
        "total_liabilities": 1678140.0, "current_liabilities": 1450000.0, "short_term_debt": 1243000.0,
        "long_term_debt": 380000.0, "total_debt": 1623000.0, "equity": 135888.0, "retained_earnings": 58000.0,
        "shares_outstanding": 4732.52, "market_price": 80.0, "beta": 0.92,
        "roe": 22.3, "roic": 16.8, "pe_ratio": 15.2, "pb_ratio": 2.9
    },
    {
        "symbol": "VCB", "year": 2023,
        "revenue": 67700.0, "cogs": 24000.0, "gross_profit": 43700.0, "ebit": 41500.0,
        "interest_expense": 3500.0, "ebt": 41200.0, "net_profit": 33010.0,
        "cfo": 22100.0, "capex": 2500.0, "free_cash_flow": 19600.0,
        "total_assets": 1839223.0, "current_assets": 720000.0, "cash_and_equivalents": 360000.0,
        "accounts_receivable": 55000.0, "inventory": 0.0,
        "total_liabilities": 1674800.0, "current_liabilities": 1460000.0, "short_term_debt": 1395000.0,
        "long_term_debt": 235000.0, "total_debt": 1630000.0, "equity": 164423.0, "retained_earnings": 72000.0,
        "shares_outstanding": 5589.09, "market_price": 88.0, "beta": 0.90,
        "roe": 24.6, "roic": 17.9, "pe_ratio": 14.5, "pb_ratio": 2.7
    },

    # =========================================================================
    # 5. MWG (Thế Giới Di Động) - Bán lẻ
    # =========================================================================
    {
        "symbol": "MWG", "year": 2021,
        "revenue": 122958.0, "cogs": 95200.0, "gross_profit": 27758.0, "ebit": 6900.0,
        "interest_expense": 620.0, "ebt": 6300.0, "net_profit": 4901.0,
        "cfo": 6800.0, "capex": 3200.0, "free_cash_flow": 3600.0,
        "total_assets": 62977.0, "current_assets": 48000.0, "cash_and_equivalents": 12500.0,
        "accounts_receivable": 3400.0, "inventory": 29000.0,
        "total_liabilities": 42600.0, "current_liabilities": 38120.0, "short_term_debt": 20400.0,
        "long_term_debt": 4480.0, "total_debt": 24880.0, "equity": 20377.0, "retained_earnings": 14500.0,
        "shares_outstanding": 1463.0, "market_price": 55.0, "beta": 1.15,
        "roe": 24.0, "roic": 15.2, "pe_ratio": 16.4, "pb_ratio": 3.8
    },
    {
        "symbol": "MWG", "year": 2022,
        "revenue": 133405.0, "cogs": 108500.0, "gross_profit": 24905.0, "ebit": 5700.0,
        "interest_expense": 780.0, "ebt": 5200.0, "net_profit": 4102.0,
        "cfo": 4200.0, "capex": 2800.0, "free_cash_flow": 1400.0,
        "total_assets": 55834.0, "current_assets": 39500.0, "cash_and_equivalents": 9800.0,
        "accounts_receivable": 3100.0, "inventory": 25700.0,
        "total_liabilities": 31890.0, "current_liabilities": 28140.0, "short_term_debt": 15200.0,
        "long_term_debt": 3750.0, "total_debt": 18950.0, "equity": 23944.0, "retained_earnings": 16800.0,
        "shares_outstanding": 1463.0, "market_price": 42.0, "beta": 1.20,
        "roe": 17.1, "roic": 11.5, "pe_ratio": 14.8, "pb_ratio": 2.4
    },
    {
        "symbol": "MWG", "year": 2023,
        "revenue": 118280.0, "cogs": 95800.0, "gross_profit": 22480.0, "ebit": 850.0,
        "interest_expense": 690.0, "ebt": 420.0, "net_profit": 168.0,
        "cfo": 2100.0, "capex": 1200.0, "free_cash_flow": 900.0,
        "total_assets": 60113.0, "current_assets": 43000.0, "cash_and_equivalents": 12200.0,
        "accounts_receivable": 2900.0, "inventory": 24800.0,
        "total_liabilities": 36700.0, "current_liabilities": 33200.0, "short_term_debt": 19800.0,
        "long_term_debt": 3500.0, "total_debt": 23300.0, "equity": 23413.0, "retained_earnings": 15100.0,
        "shares_outstanding": 1463.0, "market_price": 43.5, "beta": 1.18,
        "roe": 0.7, "roic": 0.5, "pe_ratio": 85.0, "pb_ratio": 1.8
    }
]

SEED_FOOTNOTES = [
    # HPG Footnotes
    ("HPG", 2021, "EXPANSION", "Hoàn thành Dung Quất giai đoạn 1",
     "Khu liên hợp gang thép Dung Quất 1 đã phát huy 100% công suất thiết kế 5 triệu tấn thép thô/năm, giúp biên lợi nhuận gộp đạt mức kỷ lục 27.6% và doanh thu vượt mốc 149 nghìn tỷ VNĐ."),
    ("HPG", 2022, "INVENTORY", "Dự phòng giảm giá hàng tồn kho thép cuộn", 
     "Do giá thép cuộn cán nóng (HRC) thế giới giảm sốc hơn 40% trong nửa cuối năm 2022, Hòa Phát đã trích lập dự phòng giảm giá hàng tồn kho lên tới 1,236 tỷ VNĐ. Tồn kho nguyên vật liệu quặng sắt và than mỡ nhập giá cao ảnh hưởng nặng nề đến biên lợi nhuận gộp."),
    ("HPG", 2023, "CAPEX", "Tiến độ Dự án Khu liên hợp Gang thép Dung Quất 2",
     "Tổng mức đầu tư Dự án Dung Quất 2 là 85,000 tỷ VNĐ. Tính đến cuối năm 2023, dự án đã giải ngân hơn 45% tổng vốn đầu tư, dự kiến đi vào vận hành từ quý 1/2025, nâng công suất thép thô lên hơn 14 triệu tấn/năm."),

    # NVL Footnotes
    ("NVL", 2021, "EXPANSION", "Đẩy mạnh thâu tóm quỹ đất dự án đô thị vệ tinh",
     "Tập đoàn liên tục mở rộng M&A dự án tại Đồng Nai, Bà Rịa Vũng Tàu và Bình Thuận, nâng tổng tài sản vượt 200 nghìn tỷ VNĐ nhưng khiến dòng tiền thuần HĐKD âm kỷ lục -12,540 tỷ VNĐ."),
    ("NVL", 2022, "DEBT_COVENANT", "Áp lực đáo hạn trái phiếu và vi phạm tỷ lệ tài chính",
     "Tập đoàn có hơn 21,500 tỷ VNĐ trái phiếu doanh nghiệp đáo hạn trong năm 2023-2024. Một số lô trái phiếu phát sinh sự kiện vi phạm cam kết duy trì tỷ lệ đòn bẩy tài chính và bảo đảm tài sản do các dự án Aqua City và NovaWorld Phan Thiết vướng mắc pháp lý kéo dài."),
    ("NVL", 2023, "CONTINGENT_LIABILITY", "Nghĩa vụ bảo lãnh và cam kết mua lại sản phẩm",
     "Novaland có các khoản cam kết bảo lãnh tín dụng cho người mua nhà và đối tác liên danh với tổng giá trị hơn 15,300 tỷ VNĐ. Khả năng thực hiện nghĩa vụ phụ thuộc trực tiếp vào tiến độ cấp phép pháp lý dự án của cơ quan nhà nước."),

    # VNM Footnotes
    ("VNM", 2021, "MARKET_SHARE", "Duy trì vị thế dẫn đầu thị trường sữa nội địa",
     "Vinamilk nắm giữ trên 55% thị phần ngành sữa Việt Nam với mạng lưới phân phối hơn 250,000 điểm bán lẻ và đàn bò sữa đạt hơn 160,000 con."),
    ("VNM", 2022, "COST_PRESSURE", "Chi phí nguyên vật liệu bột sữa và thức ăn chăn nuôi tăng cao",
     "Giá bột sữa nguyên liệu thế giới tăng vọt 30% do đứt gãy chuỗi cung ứng toàn cầu khiến biên lợi nhuận gộp của Vinamilk suy giảm từ 43.1% xuống 39.9%."),
    ("VNM", 2023, "DIVIDEND", "Chính sách chi trả cổ tức bằng tiền mặt trên 80%",
     "Vinamilk duy trì tỷ lệ chi trả cổ tức bằng tiền mặt trên 80% lợi nhuận sau thuế trong suốt 10 năm liên tục. Năm 2023, doanh nghiệp đã chi trả 38.5% bằng tiền mặt, thể hiện dòng tiền kinh doanh cực kỳ lành mạnh và cam kết bảo vệ lợi ích cổ đông."),

    # VCB Footnotes
    ("VCB", 2021, "CASA_RATIO", "Dẫn đầu tỷ lệ tiền gửi không kỳ hạn CASA",
     "Tỷ lệ CASA của Vietcombank đạt 35.7%, giúp ngân hàng tiếp cận nguồn vốn chi phí rẻ hàng đầu hệ thống ngân hàng thương mại Việt Nam."),
    ("VCB", 2022, "DIGITAL_BANKING", "Chuyển đổi số và tăng trưởng thu nhập ngoài lãi",
     "Vietcombank tiếp tục dẫn đầu chuyển dịch số VCB Digibank, thu hút hơn 12 triệu khách hàng cá nhân và giảm thiểu tỷ lệ chi phí trên thu nhập (CIR) xuống dưới 32%."),
    ("VCB", 2023, "ASSET_QUALITY", "Tỷ lệ bao phủ nợ xấu (LLR) kỷ lục 230%",
     "Tỷ lệ bao phủ nợ xấu (LLR) của Vietcombank đạt 230%, cao nhất toàn ngành ngân hàng. Tỷ lệ nợ xấu nội bảng kiểm soát ở mức 0.98%, tạo ra tấm đệm dự phòng rủi ro vững chắc trước các biến động vĩ mô."),

    # MWG Footnotes
    ("MWG", 2021, "COVID_RESILIENCE", "Khả năng thích ứng chuỗi cung ứng trong đại dịch",
     "Hệ thống Bách Hóa Xanh đóng vai trò cung cấp lương thực thiết yếu trong đại dịch, bù đắp sự đóng cửa tạm thời của chuỗi Thế Giới Di Động và Điện Máy Xanh."),
    ("MWG", 2022, "RESTRUCTURING_BHX", "Tái định vị toàn diện chuỗi Bách Hóa Xanh",
     "Doanh nghiệp tiến hành tái cấu trúc Bách Hóa Xanh, đóng cửa hơn 400 cửa hàng không đạt chuẩn doanh thu để tập trung vào tối ưu hóa chi phí và quản lý chuỗi cung ứng tươi sống."),
    ("MWG", 2023, "PRICE_WAR", "Cuộc chiến giá rẻ ICT và tối ưu hóa hệ thống cửa hàng",
     "Năm 2023, Thế Giới Di Động đóng cửa gần 200 cửa hàng Thế Giới Di Động và Điện Máy Xanh kém hiệu quả, tối ưu chi phí vận hành. Chuỗi Bách Hóa Xanh đạt điểm hòa vốn cấp cửa hàng vào tháng 12/2023 sau khi tái cơ cấu danh mục hàng tươi sống.")
]

def validate_g1_accounting_sat(records: List[Dict[str, Any]], tolerance: float = DEFAULT_CONFIG.gates.g1_tolerance_accounting_gap) -> Tuple[bool, List[str]]:
    """Kiểm tra Cân đối Kế toán Cổng G1: |Tài sản - (Nợ + Vốn CSH)| / Tài sản <= tolerance."""
    errors = []
    for r in records:
        sym = r["symbol"]
        yr = r["year"]
        assets = r["total_assets"]
        liab = r["total_liabilities"]
        equity = r["equity"]
        rev = r["revenue"]

        if assets <= 0:
            errors.append(f"[{sym} - {yr}] Lỗi: Tổng tài sản <= 0 ({assets})")
        if rev <= 0:
            errors.append(f"[{sym} - {yr}] Lỗi: Doanh thu <= 0 ({rev})")

        diff = abs(assets - (liab + equity))
        rel_diff = diff / max(assets, 1.0)
        if rel_diff > tolerance:
            errors.append(
                f"[{sym} - {yr}] Vi phạm G1 Accounting SAT: Lệch {rel_diff*100:.2f}% > {tolerance*100:.1f}%. "
                f"Tài sản={assets:,.0f}, Nợ={liab:,.0f}, Vốn CSH={equity:,.0f}, Tổng Nguồn vốn={liab+equity:,.0f}"
            )

    return len(errors) == 0, errors

def seed_all_data():
    """Khởi tạo và nạp dữ liệu kiểm toán vào database."""
    print("=" * 75)
    print("      KMS EXP_V1 - KHOI TAO & NAP DU LIEU KIEM TOAN CSDL DA NAM")
    print("=" * 75)

    # 1. Khởi tạo Database & Schema
    conn = init_database()
    cursor = conn.cursor()

    # 2. Kiểm định tính toàn vẹn Cổng G1 (Accounting SAT) trước khi nạp
    print("\n[*] [G1 CHECK] Dang kiem tra Can doi Ke toan (Accounting SAT) cho 15 ban ghi BCTC...")
    is_sat, errors = validate_g1_accounting_sat(SEED_FINANCIALS)
    if not is_sat:
        conn.close()
        raise ValueError("FATAL ERROR: Dữ liệu BCTC vi phạm cân đối kế toán Cổng G1:\n" + "\n".join(errors))
    print("    -> CỔNG G1 THÔNG QUA: 100% bản ghi đạt chuẩn cân đối Tài sản = Nợ + Vốn CSH (|diff| <= 2%).")

    # 3. Nạp Danh mục Doanh nghiệp
    print(f"\n[*] Dang nap danh muc {len(SEED_COMPANIES)} doanh nghiep...")
    cursor.executemany("""
    INSERT OR REPLACE INTO companies (symbol, company_name, industry, sector, exchange, is_financial_institution)
    VALUES (?, ?, ?, ?, ?, ?)
    """, SEED_COMPANIES)

    # 4. Nạp Dữ liệu Tài chính Đa năm
    print(f"[*] Dang nap {len(SEED_FINANCIALS)} ban ghi BCTC 3 nam (2021-2023)...")
    metric_keys = [
        "symbol", "year", "revenue", "cogs", "gross_profit", "ebit", "interest_expense", "ebt",
        "net_profit", "cfo", "capex", "free_cash_flow", "total_assets", "current_assets",
        "cash_and_equivalents", "accounts_receivable", "inventory", "total_liabilities",
        "current_liabilities", "short_term_debt", "long_term_debt", "total_debt", "equity",
        "retained_earnings", "shares_outstanding", "market_price", "beta", "roe", "roic",
        "pe_ratio", "pb_ratio"
    ]
    placeholders = ", ".join(["?"] * len(metric_keys))
    cols_str = ", ".join(metric_keys)

    for r in SEED_FINANCIALS:
        values = [r[k] for k in metric_keys]
        cursor.execute(f"INSERT OR REPLACE INTO financial_metrics ({cols_str}) VALUES ({placeholders})", values)

    # 5. Nạp Thuyết minh BCTC Trọng yếu
    print(f"[*] Dang nap {len(SEED_FOOTNOTES)} thuyet minh BCTC kiem toan...")
    cursor.executemany("""
    INSERT OR REPLACE INTO financial_footnotes (symbol, year, category, title, content)
    VALUES (?, ?, ?, ?, ?)
    """, SEED_FOOTNOTES)

    # 6. Đóng dấu băm SHA-256 toàn bộ Tiền đề nguyên tử vào KNOWLEDGE_VAULT
    print("[*] Dang dong dau bam SHA-256 cho toan bo Tien de vao KNOWLEDGE_VAULT...")
    n_vault_added = 0

    for r in SEED_FINANCIALS:
        sym = r["symbol"]
        yr = r["year"]
        
        # Danh mục tiền đề định lượng
        quant_items = {
            "Doanh thu thuần (tỷ)": r["revenue"],
            "Lợi nhuận gộp (tỷ)": r["gross_profit"],
            "Lợi nhuận trước thuế EBT (tỷ)": r["ebt"],
            "Lợi nhuận sau thuế LNST (tỷ)": r["net_profit"],
            "EBIT (tỷ)": r["ebit"],
            "Dòng tiền thuần từ HĐKD CFO (tỷ)": r["cfo"],
            "Chi phí đầu tư CapEx (tỷ)": r["capex"],
            "Dòng tiền tự do FCF (tỷ)": r["free_cash_flow"],
            "Tổng tài sản (tỷ)": r["total_assets"],
            "Tài sản ngắn hạn (tỷ)": r["current_assets"],
            "Tiền và tương đương tiền (tỷ)": r["cash_and_equivalents"],
            "Phải thu ngắn hạn (tỷ)": r["accounts_receivable"],
            "Hàng tồn kho (tỷ)": r["inventory"],
            "Tổng nợ phải trả (tỷ)": r["total_liabilities"],
            "Nợ ngắn hạn (tỷ)": r["current_liabilities"],
            "Vay nợ ngắn hạn (tỷ)": r["short_term_debt"],
            "Vay nợ dài hạn (tỷ)": r["long_term_debt"],
            "Tổng nợ vay có lãi (tỷ)": r["total_debt"],
            "Vốn chủ sở hữu (tỷ)": r["equity"],
            "Lợi nhuận chưa phân phối (tỷ)": r["retained_earnings"],
            "Số lượng cổ phiếu lưu hành (triệu CP)": r["shares_outstanding"],
            "Thị giá cổ phiếu (nghìn VNĐ)": r["market_price"],
            "Hệ số Beta": r["beta"],
            "ROE (%)": r["roe"],
            "ROIC (%)": r["roic"],
            "P/E": r["pe_ratio"],
            "P/B": r["pb_ratio"]
        }

        for metric_name, val in quant_items.items():
            h_code = hash_premise(sym, yr, "QUANTITATIVE", metric_name, val)
            cursor.execute("""
            INSERT OR REPLACE INTO knowledge_vault (symbol, year, category, metric_name, raw_value, hash_code)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (sym, yr, "QUANTITATIVE", metric_name, str(val), h_code))
            n_vault_added += 1

    for row in SEED_FOOTNOTES:
        sym, yr, cat, title, content = row
        h_code = hash_premise(sym, yr, f"FOOTNOTE_{cat}", title, content[:40])
        cursor.execute("""
        INSERT OR REPLACE INTO knowledge_vault (symbol, year, category, metric_name, raw_value, hash_code)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (sym, yr, f"FOOTNOTE_{cat}", title, content, h_code))
        n_vault_added += 1

    conn.commit()

    # Kiểm tra số lượng
    cursor.execute("SELECT COUNT(*) FROM companies")
    n_companies = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM financial_metrics")
    n_metrics = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM financial_footnotes")
    n_footnotes = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM knowledge_vault")
    n_vault = cursor.fetchone()[0]

    conn.close()

    print(f"\n[+] SEEDING HOAN TAT THANG LOI:")
    print(f"    - Doanh nghiệp: {n_companies} mã")
    print(f"    - Bản ghi BCTC: {n_metrics} niên độ (2021-2023)")
    print(f"    - Thuyết minh BCTC: {n_footnotes} đề mục trọng yếu")
    print(f"    - Knowledge Vault: {n_vault} Tiền đề nguyên tử đã niêm phong mã băm SHA-256")
    print(f"    - CSDL đặt tại: {DB_PATH}")
    print("=" * 75)

if __name__ == "__main__":
    seed_all_data()
