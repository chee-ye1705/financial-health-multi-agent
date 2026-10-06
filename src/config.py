# -*- coding: utf-8 -*-
"""
src/config.py - Cấu hình Hệ thống Quản trị Tri thức Phân tích Đầu tư (KMS exp_v1)
"""

import os
from pathlib import Path
from dataclasses import dataclass, field
from enum import Enum

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "stock_knowledge.db"

# Muối băm mật mã tăng cường tính toàn vẹn (Salt Secret)
SALT_SECRET = os.getenv("KMS_SALT_SECRET", "TNT_KMS_EXP_V1_2026_SECRET_KEY")

class RecommendationType(str, Enum):
    STRONG_BUY = "MUA_MANH"
    BUY = "MUA"
    HOLD = "NAM_GIU"
    REDUCE = "HA_TY_TRONG"
    SELL = "BAN_THOAT_VI_THE"

class FinancialHealthTier(str, Enum):
    EXCELLENT = "HANG_A_XUAT_SAC"
    STABLE = "HANG_B_ON_DINH"
    WATCHLIST = "HANG_C_CANH_BAO"
    DISTRESSED = "HANG_D_NGUY_CO_CAO"
    MANIPULATION_RISK = "HANG_F_RUI_RO_GIAN_LAN"

@dataclass
class GateThresholds:
    g1_tolerance_accounting_gap: float = 0.02  # Chênh lệch tối đa 2% cho Bảng CĐKT
    g6_interest_rate_shock_bps: float = 300.0   # Sốc lãi suất +300 bps (3.0%)

@dataclass
class DistressThresholds:
    altman_z_safe_upper: float = 2.99
    altman_z_grey_lower: float = 1.81
    altman_z_double_prime_safe: float = 2.60
    altman_z_double_prime_grey: float = 1.10
    ohlson_bankruptcy_cutoff: float = 0.35
    beneish_manipulation_threshold: float = -1.78

@dataclass
class ValuationAssumptions:
    risk_free_rate: float = 0.045         # Lãi suất phi rủi ro Việt Nam (Trái phiếu CP 10Y ~4.5%)
    equity_risk_premium: float = 0.085    # Phần bù rủi ro vốn cổ phần thị trường VN ~8.5%
    corporate_tax_rate: float = 0.20      # Thuế TNDN chuẩn 20%
    terminal_growth_rate: float = 0.035   # Tăng trưởng dài hạn vĩnh viễn 3.5%
    monte_carlo_simulations: int = 5000   # Số lần mô phỏng Monte Carlo

@dataclass
class KMSConfig:
    gates: GateThresholds = field(default_factory=GateThresholds)
    distress: DistressThresholds = field(default_factory=DistressThresholds)
    valuation: ValuationAssumptions = field(default_factory=ValuationAssumptions)

DEFAULT_CONFIG = KMSConfig()
