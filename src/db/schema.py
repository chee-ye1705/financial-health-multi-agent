# -*- coding: utf-8 -*-
"""
src/db/schema.py - Lược đồ Cơ sở Dữ liệu Quan hệ & Kho Tri thức CSDL Đa năm (SQLite)
Phục vụ 5 trụ cột KMS exp_v1:
1. Thông tin doanh nghiệp & Phân loại ngành
2. BCTC 3 năm chuẩn hóa (2021-2023) với đầy đủ chỉ tiêu CĐKT, KQKD, LCTT
3. Thuyết minh BCTC kiểm toán (Footnotes)
4. Kho lưu trữ Tiền đề nguyên tử đã đóng dấu băm SHA-256 (Knowledge Vault)
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import sqlite3
from src.config import DB_PATH

def init_database(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Khởi tạo cấu trúc các bảng trong SQLite Database."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Kích hoạt Foreign Key
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Bảng Thông tin Doanh nghiệp
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS companies (
        symbol TEXT PRIMARY KEY,
        company_name TEXT NOT NULL,
        industry TEXT NOT NULL,
        sector TEXT NOT NULL,
        exchange TEXT NOT NULL,
        is_financial_institution INTEGER DEFAULT 0  -- 1: Ngân hàng/Tài chính (như VCB), 0: Phi tài chính
    );
    """)

    # 2. Bảng Chỉ số Tài chính Định lượng Toàn diện Đa năm
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS financial_metrics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        symbol TEXT NOT NULL,
        year INTEGER NOT NULL,
        
        -- Kết quả Kinh doanh (KQKD)
        revenue REAL,              -- Doanh thu thuần / Thu nhập hoạt động (tỷ VNĐ)
        cogs REAL,                 -- Giá vốn hàng bán (tỷ VNĐ)
        gross_profit REAL,         -- Lợi nhuận gộp (tỷ VNĐ)
        ebit REAL,                 -- Lợi nhuận trước lãi vay và thuế (tỷ VNĐ)
        interest_expense REAL,     -- Chi phí lãi vay (tỷ VNĐ)
        ebt REAL,                  -- Lợi nhuận trước thuế (tỷ VNĐ)
        net_profit REAL,           -- Lợi nhuận sau thuế (tỷ VNĐ)
        
        -- Dòng tiền (LCTT)
        cfo REAL,                  -- Dòng tiền thuần từ HĐKD (tỷ VNĐ)
        capex REAL,                -- Chi phí đầu tư TSCĐ (tỷ VNĐ)
        free_cash_flow REAL,       -- Dòng tiền tự do FCF = CFO - CapEx (tỷ VNĐ)
        
        -- Cân đối Kế toán (CĐKT)
        total_assets REAL,         -- Tổng tài sản (tỷ VNĐ)
        current_assets REAL,       -- Tài sản ngắn hạn (tỷ VNĐ)
        cash_and_equivalents REAL, -- Tiền và tương đương tiền (tỷ VNĐ)
        accounts_receivable REAL,  -- Phải thu ngắn hạn (tỷ VNĐ)
        inventory REAL,            -- Hàng tồn kho (tỷ VNĐ)
        
        total_liabilities REAL,    -- Tổng nợ phải trả (tỷ VNĐ)
        current_liabilities REAL,  -- Nợ ngắn hạn phải trả (tỷ VNĐ)
        short_term_debt REAL,      -- Vay nợ ngắn hạn (tỷ VNĐ)
        long_term_debt REAL,       -- Vay nợ dài hạn (tỷ VNĐ)
        total_debt REAL,           -- Tổng nợ vay có lãi (tỷ VNĐ)
        equity REAL,               -- Vốn chủ sở hữu (tỷ VNĐ)
        retained_earnings REAL,    -- Lợi nhuận chưa phân phối (tỷ VNĐ)
        
        -- Dữ liệu thị trường & Cổ phiếu
        shares_outstanding REAL,   -- Số lượng cổ phiếu lưu hành (triệu CP)
        market_price REAL,         -- Thị giá cổ phiếu (nghìn VNĐ/CP)
        beta REAL,                 -- Hệ số rủi ro thị trường Beta
        
        -- Tỷ số tài chính quan trọng
        roe REAL,                  -- Tỷ suất sinh lời trên VCSH (%)
        roic REAL,                 -- Tỷ suất sinh lời trên vốn đầu tư (%)
        pe_ratio REAL,             -- Hệ số P/E
        pb_ratio REAL,             -- Hệ số P/B
        
        UNIQUE(symbol, year),
        FOREIGN KEY (symbol) REFERENCES companies(symbol) ON DELETE CASCADE
    );
    """)

    # 3. Bảng Thuyết minh BCTC Trọng yếu (Phi cấu trúc / Bán cấu trúc)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS financial_footnotes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        symbol TEXT NOT NULL,
        year INTEGER NOT NULL,
        category TEXT NOT NULL,    -- 'INVENTORY', 'RECEIVABLES', 'DEBT_COVENANT', 'CONTINGENT_LIABILITY', 'CAPEX', 'DIVIDEND', 'ASSET_QUALITY', 'RESTRUCTURING'
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        FOREIGN KEY (symbol) REFERENCES companies(symbol) ON DELETE CASCADE
    );
    """)

    # 4. Bảng KNOWLEDGE VAULT: Kho lưu trữ mã băm bất biến của các Tiền đề (Premises)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS knowledge_vault (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        symbol TEXT NOT NULL,
        year INTEGER NOT NULL,
        category TEXT NOT NULL,
        metric_name TEXT NOT NULL,
        raw_value TEXT NOT NULL,
        hash_code TEXT UNIQUE NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (symbol) REFERENCES companies(symbol) ON DELETE CASCADE
    );
    """)

    conn.commit()
    return conn

if __name__ == "__main__":
    conn = init_database()
    print("Database initialized successfully at:", DB_PATH)
    conn.close()
