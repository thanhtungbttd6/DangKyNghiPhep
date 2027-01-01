"""Mở file dữ liệu (SQLite) và tạo bảng. Đổi cấu trúc: tăng ``PHIEN_BAN_LUOC_DO`` và viết bước nâng cấp."""

from __future__ import annotations

import sqlite3
from pathlib import Path

PHIEN_BAN_LUOC_DO = 1

_BANG = """
CREATE TABLE IF NOT EXISTS thong_tin (khoa TEXT PRIMARY KEY, gia_tri TEXT NOT NULL);

CREATE TABLE IF NOT EXISTS don_vi (
    id INTEGER PRIMARY KEY,
    ten TEXT NOT NULL UNIQUE,
    ky_hieu TEXT NOT NULL DEFAULT '',
    la_dai_doi INTEGER NOT NULL DEFAULT 1,      -- 1: đơn của đơn vị này qua chỉ huy đại đội trước
    thu_tu INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS quan_nhan (
    id INTEGER PRIMARY KEY,
    ma TEXT NOT NULL UNIQUE,                    -- in trên thẻ QR, ví dụ QN0012
    ho_ten TEXT NOT NULL,
    loai TEXT NOT NULL DEFAULT 'si_quan',
    cap_bac TEXT NOT NULL DEFAULT '',
    chuc_vu TEXT NOT NULL DEFAULT '',
    don_vi_id INTEGER NOT NULL REFERENCES don_vi(id),
    nam_sinh INTEGER,
    nhap_ngu TEXT NOT NULL DEFAULT '',          -- YYYY-MM
    que_quan TEXT NOT NULL DEFAULT '',
    so_dien_thoai TEXT NOT NULL DEFAULT '',
    cong_them INTEGER NOT NULL DEFAULT 0,       -- ngày phép cộng thêm do đóng quân xa: 0, 5, 10
    dang_cong_tac INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS don_nghi (
    id INTEGER PRIMARY KEY,
    ma TEXT NOT NULL UNIQUE,                    -- in trên giấy nghỉ, ví dụ P27-0012
    quan_nhan_id INTEGER NOT NULL REFERENCES quan_nhan(id),
    loai TEXT NOT NULL,
    tu_ngay TEXT NOT NULL, gio_di TEXT NOT NULL,
    den_ngay TEXT NOT NULL, gio_ve TEXT NOT NULL,
    ngay_duong INTEGER NOT NULL DEFAULT 0,
    so_ngay INTEGER NOT NULL,
    noi_nghi TEXT NOT NULL DEFAULT '',
    ly_do TEXT NOT NULL DEFAULT '',
    phuong_tien TEXT NOT NULL DEFAULT '',
    so_dien_thoai TEXT NOT NULL DEFAULT '',
    cach_dang_ky TEXT NOT NULL DEFAULT 'may',
    trang_thai TEXT NOT NULL,
    di_luc TEXT, ve_luc TEXT
);
CREATE INDEX IF NOT EXISTS don_theo_nguoi ON don_nghi(quan_nhan_id, tu_ngay);

CREATE TABLE IF NOT EXISTS dien_bien (          -- mọi việc đã xảy ra với đơn, theo thứ tự
    id INTEGER PRIMARY KEY,
    don_id INTEGER NOT NULL REFERENCES don_nghi(id),
    hanh_dong TEXT NOT NULL,
    tu_trang_thai TEXT NOT NULL DEFAULT '',
    luc TEXT NOT NULL,
    nguoi TEXT NOT NULL DEFAULT '',
    y_kien TEXT NOT NULL DEFAULT ''
);
CREATE INDEX IF NOT EXISTS dien_bien_theo_don ON dien_bien(don_id);
"""


def chuan_bi(kn: sqlite3.Connection) -> None:
    kn.row_factory = sqlite3.Row
    kn.execute("PRAGMA foreign_keys = ON")
    kn.executescript(_BANG)
    kn.execute("INSERT INTO thong_tin VALUES ('phien_ban_luoc_do', ?) ON CONFLICT(khoa) DO UPDATE SET gia_tri ="
               " excluded.gia_tri", (str(PHIEN_BAN_LUOC_DO),))
    kn.commit()


def mo(duong_dan: Path) -> sqlite3.Connection:
    kn = sqlite3.connect(str(duong_dan), timeout=10)
    kn.execute("PRAGMA journal_mode = WAL")
    chuan_bi(kn)
    return kn
