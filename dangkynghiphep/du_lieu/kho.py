"""``Kho``: nơi duy nhất đọc, ghi sổ. Giao diện không viết câu lệnh SQL, chỉ gọi các hàm ở đây."""

from __future__ import annotations

import re
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path

from dangkynghiphep.du_lieu import csdl
from dangkynghiphep.nghiep_vu import canh_bao, danh_muc, kiem_tra, phep, thong_ke
from dangkynghiphep.nghiep_vu.kiem_tra import NhanXet
from dangkynghiphep.nghiep_vu.phep import CaiDat
from dangkynghiphep.nghiep_vu.thoi_gian import doc_thang, khoang, ngay
from dangkynghiphep.nghiep_vu.van_ban import gop_khoang_trang, khoa_so_khop, viet_hoa_ho_ten

_DON = """SELECT d.*, q.ho_ten, q.ma AS ma_quan_nhan, q.cap_bac, q.chuc_vu, q.loai AS loai_quan_nhan, q.nhap_ngu,
    q.que_quan, q.cong_them, q.don_vi_id, v.ten AS don_vi, v.ky_hieu
    FROM don_nghi d JOIN quan_nhan q ON q.id = d.quan_nhan_id JOIN don_vi v ON v.id = q.don_vi_id"""
_QUAN_NHAN = "SELECT q.*, v.ten AS don_vi, v.ky_hieu FROM quan_nhan q JOIN don_vi v ON v.id = q.don_vi_id"


_COT_DON = ["loai", "tu_ngay", "gio_di", "den_ngay", "gio_ve", "ngay_duong", "so_ngay", "noi_nghi", "ly_do", "phuong_tien",
            "so_dien_thoai"]


def _chu(v):
    return str(v) if isinstance(v, date) else v


def _dau(ds) -> str:
    return ",".join("?" * len(ds))


class Kho:
    def __init__(self, duong_dan: Path | str):
        self.duong_dan = Path(duong_dan)
        self._kn: sqlite3.Connection = csdl.mo(self.duong_dan)
        self.nap_cai_dat()

    # ---------- chung ----------
    def dong(self) -> None:
        self._kn.close()

    @contextmanager
    def giao_dich(self):
        """Nhiều lệnh ghi đi cùng nhau: lỗi giữa chừng thì không ghi gì."""
        try:
            yield self._kn
            self._kn.commit()
        except BaseException:
            self._kn.rollback()
            raise

    def _ds(self, sql: str, ts=()) -> list[dict]:
        return [dict(d) for d in self._kn.execute(sql, ts)]

    def lay_thong_tin(self, khoa: str, mac_dinh: str = "") -> str:
        d = self._kn.execute("SELECT gia_tri FROM thong_tin WHERE khoa = ?", (khoa,)).fetchone()
        return d[0] if d else mac_dinh

    def dat_thong_tin(self, **gia_tri) -> None:
        with self.giao_dich() as kn:
            kn.executemany("INSERT INTO thong_tin VALUES (?, ?) ON CONFLICT(khoa) DO UPDATE SET gia_tri ="
                           " excluded.gia_tri", [(k, str(v)) for k, v in gia_tri.items()])
        self.nap_cai_dat()

    def nap_cai_dat(self) -> None:
        self.cai_dat = CaiDat.tu({d["khoa"]: d["gia_tri"] for d in self._ds("SELECT * FROM thong_tin")})

    @property
    def la_mau(self) -> bool:
        return bool(self.lay_thong_tin("mau_ngay"))

    # ---------- đơn vị ----------
    def cac_don_vi(self) -> list[dict]:
        return self._ds("SELECT v.*, (SELECT COUNT(*) FROM quan_nhan q WHERE q.don_vi_id = v.id AND q.dang_cong_tac)"
                        " AS quan_so FROM don_vi v ORDER BY thu_tu, id")

    def luu_don_vi(self, ten: str, ky_hieu: str, don_vi_id: int | None = None) -> int:
        ten, ky_hieu = gop_khoang_trang(ten), gop_khoang_trang(ky_hieu)
        if not ten:
            raise ValueError("Hãy ghi tên đơn vị.")
        if any(khoa_so_khop(v["ten"]) == khoa_so_khop(ten) and v["id"] != don_vi_id for v in self.cac_don_vi()):
            raise ValueError(f"Đã có đơn vị tên “{ten}”.")
        with self.giao_dich() as kn:
            if don_vi_id:
                kn.execute("UPDATE don_vi SET ten = ?, ky_hieu = ? WHERE id = ?", (ten, ky_hieu, don_vi_id))
                return don_vi_id
            return kn.execute("INSERT INTO don_vi(ten, ky_hieu, thu_tu) VALUES (?, ?,"
                              " (SELECT COALESCE(MAX(thu_tu), 0) + 1 FROM don_vi))",
                              (ten, ky_hieu)).lastrowid

    def xoa_don_vi(self, don_vi_id: int) -> None:
        if self._kn.execute("SELECT 1 FROM quan_nhan WHERE don_vi_id = ?", (don_vi_id,)).fetchone():
            raise ValueError("Đơn vị này còn quân nhân. Hãy chuyển họ sang đơn vị khác trước.")
        with self.giao_dich() as kn:
            kn.execute("DELETE FROM don_vi WHERE id = ?", (don_vi_id,))

    # ---------- quân nhân ----------
    def cac_quan_nhan(self, don_vi_id: int | None = None, tim: str = "", ca_da_chuyen: bool = False) -> list[dict]:
        ds = self._ds(f"{_QUAN_NHAN} WHERE (? IS NULL OR q.don_vi_id = ?) AND (? OR q.dang_cong_tac)"
                      " ORDER BY v.thu_tu, q.id", (don_vi_id, don_vi_id, int(ca_da_chuyen)))
        khoa = khoa_so_khop(tim)
        return [q for q in ds if khoa in khoa_so_khop(f"{q['ho_ten']} {q['ma']} {q['chuc_vu']} {q['don_vi']}")]

    def quan_nhan(self, quan_nhan_id: int) -> dict:
        return self._ds(f"{_QUAN_NHAN} WHERE q.id = ?", (quan_nhan_id,))[0]

    def quan_nhan_theo_ma(self, ma: str) -> dict | None:
        ds = self._ds(f"{_QUAN_NHAN} WHERE q.ma = ? AND q.dang_cong_tac", (ma.strip().upper(),))
        return ds[0] if ds else None

    def luu_quan_nhan(self, du_lieu: dict, quan_nhan_id: int | None = None) -> int:
        with self.giao_dich() as kn:
            return self._luu_quan_nhan(kn, du_lieu, quan_nhan_id)

    def luu_nhieu_quan_nhan(self, ds: list[dict]) -> int:
        """Nhập từ Excel: ghi tất cả hoặc không ghi gì."""
        with self.giao_dich() as kn:
            for q in ds:
                self._luu_quan_nhan(kn, q, None)
        return len(ds)

    def _luu_quan_nhan(self, kn, du_lieu: dict, quan_nhan_id: int | None) -> int:
        q = {"loai": "si_quan", "cap_bac": "", "chuc_vu": "", "nam_sinh": None, "nhap_ngu": "", "que_quan": "",
             "so_dien_thoai": "", "cong_them": 0, **du_lieu}
        q["ho_ten"] = viet_hoa_ho_ten(q["ho_ten"])
        if not q["ho_ten"]:
            raise ValueError("Hãy ghi họ và tên.")
        if not q.get("don_vi_id"):
            raise ValueError("Hãy chọn đơn vị.")
        q["nhap_ngu"] = doc_thang(q["nhap_ngu"])
        q["nam_sinh"] = int(q["nam_sinh"]) if q["nam_sinh"] else None
        if q["nam_sinh"] and not 1940 <= q["nam_sinh"] <= date.today().year - 17:
            raise ValueError("Năm sinh chưa đúng.")
        q["so_dien_thoai"] = re.sub(r"[^\d+]", "", str(q["so_dien_thoai"] or ""))
        cot = ["ho_ten", "loai", "cap_bac", "chuc_vu", "don_vi_id", "nam_sinh", "nhap_ngu", "que_quan", "so_dien_thoai",
               "cong_them"]
        gia_tri = [gop_khoang_trang(q[c]) if c in ("cap_bac", "chuc_vu", "que_quan") else q[c] for c in cot]
        if quan_nhan_id:
            kn.execute(f"UPDATE quan_nhan SET {', '.join(c + ' = ?' for c in cot)} WHERE id = ?",
                       (*gia_tri, quan_nhan_id))
            return quan_nhan_id
        so = kn.execute("SELECT COALESCE(MAX(CAST(SUBSTR(ma, 3) AS INTEGER)), 0) + 1 FROM quan_nhan").fetchone()[0]
        return kn.execute(f"INSERT INTO quan_nhan(ma, {', '.join(cot)}) VALUES (?, {_dau(cot)})",
                          (f"QN{so:04d}", *gia_tri)).lastrowid

    def cho_chuyen(self, quan_nhan_id: int, dang_cong_tac: bool = False) -> None:
        """Chuyển đơn vị khác, xuất ngũ: không xoá, chỉ bỏ khỏi danh sách để giữ lịch sử."""
        if not dang_cong_tac and self._kn.execute(
                "SELECT 1 FROM don_nghi WHERE quan_nhan_id = ? AND trang_thai IN"
                f" ({_dau(danh_muc.CHO_DUYET)}, 'da_duyet', 'dang_nghi')",
                (quan_nhan_id, *danh_muc.CHO_DUYET)).fetchone():
            raise ValueError("Đồng chí này còn đợt nghỉ chưa xong. Hãy huỷ hoặc ghi đã về trước.")
        with self.giao_dich() as kn:
            kn.execute("UPDATE quan_nhan SET dang_cong_tac = ? WHERE id = ?", (int(dang_cong_tac), quan_nhan_id))

    def phep_nam(self, qn: dict, nam: int, bo_don: int | None = None) -> dict:
        """Tiêu chuẩn, đã dùng (kể cả đợt sắp nghỉ), còn lại. ``dang_cho`` chỉ khác 0 với đơn chưa duyệt từ bản 0.1."""
        don = [d for d in self.cac_don(quan_nhan_id=qn["id"]) if d["id"] != bo_don]
        tc = phep.tieu_chuan(qn["nhap_ngu"], qn["cong_them"], nam, self.cai_dat)
        dung = thong_ke.da_dung(qn["id"], nam, don, self.cai_dat)
        ca_cho = thong_ke.da_dung(qn["id"], nam, don, self.cai_dat, True)
        return {"nam": nam, "tieu_chuan": tc, "da_dung": dung, "dang_cho": ca_cho - dung, "con": tc - ca_cho}

    # ---------- đơn nghỉ ----------
    def cac_don(self, trang_thai=None, quan_nhan_id: int | None = None, tu: date | None = None,
                den: date | None = None, don_vi_id: int | None = None, tim: str = "") -> list[dict]:
        """Các đợt nghỉ chạm khoảng ``tu`` – ``den``, mới nhất trước."""
        dk, ts = ["1"], []
        if trang_thai:
            dk.append(f"d.trang_thai IN ({_dau(trang_thai)})")
            ts += trang_thai
        for cot, gia_tri in (("d.quan_nhan_id = ?", quan_nhan_id), ("q.don_vi_id = ?", don_vi_id),
                             ("d.den_ngay >= ?", tu and tu.isoformat()), ("d.tu_ngay <= ?", den and den.isoformat())):
            if gia_tri is not None:
                dk.append(cot)
                ts.append(gia_tri)
        ds = self._ds(f"{_DON} WHERE {' AND '.join(dk)} ORDER BY d.tu_ngay DESC, d.id DESC", ts)
        khoa = khoa_so_khop(tim)
        return [d for d in ds if khoa in khoa_so_khop(f"{d['ho_ten']} {d['ma']} {d['noi_nghi']} {d['don_vi']}")]

    def don(self, don_id: int) -> dict:
        return self._ds(f"{_DON} WHERE d.id = ?", (don_id,))[0]

    def don_theo_ma(self, ma: str) -> dict | None:
        ds = self._ds(f"{_DON} WHERE d.ma = ?", (ma.strip().upper(),))
        return ds[0] if ds else None

    def dien_bien(self, don_id: int) -> list[dict]:
        return self._ds("SELECT * FROM dien_bien WHERE don_id = ? ORDER BY id", (don_id,))

    def xem_truoc(self, don: dict, hom_nay: date | None = None) -> list[NhanXet]:
        qn = self.quan_nhan(don["quan_nhan_id"])
        con = self.phep_nam(qn, ngay(don["tu_ngay"]).year, don.get("id"))["con"]
        return kiem_tra.xem_don(don, qn, self.cac_don(danh_muc.CON_HIEU_LUC), self.cac_quan_nhan(), con, self.cai_dat,
                                hom_nay or date.today())

    def _xet(self, kn, du_lieu: dict, luc: datetime) -> dict:
        """Kiểm tra và chuẩn hoá một đợt nghỉ trước khi ghi. Không hợp lệ thì báo ``ValueError`` lời cho cán bộ."""
        d = {"gio_di": "07:00", "gio_ve": "17:00", "ngay_duong": 0, "noi_nghi": "", "ly_do": "", "phuong_tien": "",
             "so_dien_thoai": "", **du_lieu}
        if d["loai"] not in danh_muc.LOAI_NGHI:
            raise ValueError("Hãy chọn loại nghỉ.")
        d["tu_ngay"], d["den_ngay"] = ngay(d["tu_ngay"]), ngay(d["den_ngay"])
        d["noi_nghi"], d["ly_do"] = gop_khoang_trang(d["noi_nghi"])[:200], gop_khoang_trang(d["ly_do"])[:300]
        if d["tu_ngay"] == d["den_ngay"] and d["gio_ve"] <= d["gio_di"]:
            raise ValueError("Giờ về phải sau giờ đi.")
        if d["loai"] == "tranh_thu":
            d["ngay_duong"] = 0
        loi = kiem_tra.bi_chan(self.xem_truoc(d, luc.date()))
        if loi:
            raise ValueError(loi)
        d["so_ngay"] = phep.so_ngay_nghi(d["loai"], d["tu_ngay"], d["den_ngay"], d["ngay_duong"], self.cai_dat)
        if d["so_ngay"] < 1:
            raise ValueError("Số ngày đi đường đang nhiều bằng cả đợt nghỉ. Hãy xem lại.")
        d["dau_ma"] = f"{'T' if d['loai'] == 'tranh_thu' else 'P'}{d['tu_ngay']:%y}-"
        return d

    @staticmethod
    def _so_moi(kn, dau: str) -> str:
        so = kn.execute("SELECT COALESCE(MAX(CAST(SUBSTR(ma, 5) AS INTEGER)), 0) + 1 FROM don_nghi WHERE ma LIKE ?",
                        (dau + "%",)).fetchone()[0]
        return f"{dau}{so:04d}"

    def dang_ky(self, du_lieu: dict, luc: datetime | None = None) -> int:
        """Ghi một đợt nghỉ. Người nhập là người duyệt nên ghi xong là có hiệu lực. Đợt đã qua thì ghi luôn là đã về đúng hẹn."""
        luc = luc or datetime.now()
        if not self.quan_nhan(du_lieu["quan_nhan_id"])["dang_cong_tac"]:
            raise ValueError("Đồng chí này không còn trong danh sách đơn vị.")
        with self.giao_dich() as kn:
            kn.execute("BEGIN IMMEDIATE")
            d = self._xet(kn, du_lieu, luc)
            cot = ["quan_nhan_id", *_COT_DON]
            don_id = kn.execute(f"INSERT INTO don_nghi(ma, trang_thai, {', '.join(cot)}) VALUES (?, 'da_duyet', {_dau(cot)})",
                                (self._so_moi(kn, d["dau_ma"]), *(_chu(d[c]) for c in cot))).lastrowid
            self._ghi(kn, don_id, "dang_ky", "", "", luc)
            ve = f"{d['den_ngay']}T{d['gio_ve']}:00"
            if ve <= luc.isoformat():
                kn.execute("UPDATE don_nghi SET trang_thai = 'da_ve', di_luc = ?, ve_luc = ? WHERE id = ?",
                           (f"{d['tu_ngay']}T{d['gio_di']}:00", ve, don_id))
        self.cap_nhat_ngay_di(luc)
        return don_id

    def sua_don(self, don_id: int, du_lieu: dict, luc: datetime | None = None) -> None:
        """Sửa ngày, nơi nghỉ, lý do… hoặc gia hạn. Người đã ghi về thì giữ nguyên giờ về."""
        luc = luc or datetime.now()
        with self.giao_dich() as kn:
            kn.execute("BEGIN IMMEDIATE")
            cu = self.don(don_id)
            if cu["trang_thai"] not in danh_muc.DUOC_NGHI:
                raise ValueError("Đợt nghỉ này không còn hiệu lực nên không sửa được.")
            d = self._xet(kn, {**du_lieu, "id": don_id, "quan_nhan_id": cu["quan_nhan_id"]}, luc)
            if cu["ve_luc"] and cu["ve_luc"][:10] < str(d["tu_ngay"]):
                raise ValueError("Đồng chí này đã về trước ngày đi mới. Hãy xem lại ngày.")
            ma = cu["ma"] if cu["ma"].startswith(d["dau_ma"]) else self._so_moi(kn, d["dau_ma"])
            tt, di = cu["trang_thai"], cu["di_luc"]
            if tt == "dang_nghi" and f"{d['tu_ngay']}T{d['gio_di']}:00" > luc.isoformat():
                tt, di = "da_duyet", None       # dời ngày đi về sau
            kn.execute(f"UPDATE don_nghi SET ma = ?, trang_thai = ?, di_luc = ?, {', '.join(c + ' = ?' for c in _COT_DON)} WHERE id = ?",
                       (ma, tt, di, *(_chu(d[c]) for c in _COT_DON), don_id))
            self._ghi(kn, don_id, "sua", cu["trang_thai"], f"Trước khi sửa: {khoang(cu['tu_ngay'], cu['den_ngay'])}", luc)
        self.cap_nhat_ngay_di(luc)

    def cap_nhat_ngay_di(self, bay_gio: datetime | None = None) -> int:
        """Đến giờ đi thì tự chuyển sang đang nghỉ, người quản lý chỉ cần ghi lúc về. Trả số đợt vừa chuyển."""
        luc = (bay_gio or datetime.now()).isoformat(timespec="seconds")
        with self.giao_dich() as kn:
            return kn.execute("UPDATE don_nghi SET trang_thai = 'dang_nghi', di_luc = tu_ngay || 'T' || gio_di || ':00'"
                              " WHERE trang_thai = 'da_duyet' AND tu_ngay || 'T' || gio_di || ':00' <= ?", (luc,)).rowcount

    def _ghi(self, kn, don_id: int, hanh_dong: str, tu_trang_thai: str, y_kien: str, luc: datetime) -> None:
        kn.execute("INSERT INTO dien_bien(don_id, hanh_dong, tu_trang_thai, luc, y_kien) VALUES (?, ?, ?, ?, ?)",
                   (don_id, hanh_dong, tu_trang_thai, luc.isoformat(timespec="seconds"), gop_khoang_trang(y_kien)))

    def _chuyen(self, don_id: int, tu: tuple, den: str, hanh_dong: str, y_kien: str = "", luc: datetime | None = None, **cot) -> None:
        with self.giao_dich() as kn:
            hien = kn.execute("SELECT trang_thai FROM don_nghi WHERE id = ?", (don_id,)).fetchone()[0]
            if hien not in tu:
                raise ValueError("Đợt nghỉ này vừa thay đổi. Hãy mở lại để xem trạng thái mới.")
            dat = ", ".join(["trang_thai = ?", *(f"{c} = ?" for c in cot)])
            kn.execute(f"UPDATE don_nghi SET {dat} WHERE id = ?", (den, *cot.values(), don_id))
            self._ghi(kn, don_id, hanh_dong, hien, y_kien, luc or datetime.now())

    def dong_y(self, don_id: int, luc: datetime | None = None) -> None:
        """Duyệt một đơn còn chờ từ bản 0.1."""
        self._chuyen(don_id, danh_muc.CHO_DUYET, "da_duyet", "dong_y", luc=luc)
        self.cap_nhat_ngay_di(luc)

    def huy(self, don_id: int, luc: datetime | None = None) -> None:
        self._chuyen(don_id, (*danh_muc.CHO_DUYET, "da_duyet", "dang_nghi"), "da_huy", "huy", luc=luc)

    def ghi_ve(self, don_id: int, ve_luc: datetime | None = None, luc: datetime | None = None) -> None:
        """``ve_luc``: lúc về thực tế, có thể ghi bổ sung sau. ``luc``: lúc ghi vào sổ."""
        luc = luc or datetime.now()
        ve_luc = ve_luc or luc
        d = self.don(don_id)
        if ve_luc > luc:
            raise ValueError("Giờ về đang ở phía trước. Hãy xem lại.")
        if ve_luc.isoformat() < f"{d['tu_ngay']}T{d['gio_di']}":
            raise ValueError("Giờ về đang trước giờ đi. Hãy xem lại.")
        self._chuyen(don_id, ("dang_nghi",), "da_ve", "ve", f"Về lúc {ve_luc:%H:%M %d/%m/%Y}", luc=luc, ve_luc=ve_luc.isoformat(timespec="seconds"))

    def viec_truoc(self, don_id: int) -> dict | None:
        """Việc gần nhất còn quay lại được (bấm nhầm về, nhầm huỷ)."""
        ds = self.dien_bien(don_id)
        return ds[-1] if len(ds) > 1 and ds[-1]["hanh_dong"] in ("ve", "huy", "khong_duyet", "dong_y") else None

    def quay_lai(self, don_id: int) -> str:
        """Bấm nhầm: trả đơn về trạng thái trước việc gần nhất. Diễn biến vẫn ghi lại đầy đủ."""
        viec = self.viec_truoc(don_id)
        if not viec:
            raise ValueError("Không có bước nào để quay lại.")
        d = self.don(don_id)
        truoc = viec["tu_trang_thai"]
        if d["trang_thai"] in ("khong_duyet", "da_huy"):        # trong lúc đó có thể đã nhập đợt khác trùng ngày
            loi = kiem_tra.bi_chan(self.xem_truoc(d))
            if loi:
                raise ValueError(loi)
        cot = {"ve_luc": None} if viec["hanh_dong"] == "ve" else {}
        self._chuyen(don_id, (d["trang_thai"],), truoc, "quay_lai",
                     y_kien=f"Bỏ: {danh_muc.HANH_DONG[viec['hanh_dong']].lower()}", **cot)
        self.cap_nhat_ngay_di()
        return truoc

    # ---------- tổng hợp ----------
    def tong_quan(self, bay_gio: datetime | None = None) -> dict:
        bay_gio = bay_gio or datetime.now()
        qn, don = self.cac_quan_nhan(), self.cac_don(danh_muc.CON_HIEU_LUC)
        vang: dict[int, dict] = {}
        for d in don:
            if d["trang_thai"] == "dang_nghi":
                vang[d["quan_nhan_id"]] = d
        don_vi = [{**v, "vang": sum(d["don_vi_id"] == v["id"] for d in vang.values())} for v in self.cac_don_vi()]
        return {
            "quan_so": len(qn), "vang": list(vang.values()), "co_mat": len(qn) - len(vang), "don_vi": don_vi,
            "canh_bao": canh_bao.lap(qn, don, don_vi, self.cai_dat, bay_gio),
        }

    def thong_ke(self, tu: date, den: date, don_vi_id: int | None = None, hom_nay: date | None = None) -> dict:
        don_vi = [v for v in self.cac_don_vi() if don_vi_id in (None, v["id"])]
        return thong_ke.gop(self.cac_quan_nhan(don_vi_id), self.cac_don(danh_muc.DUOC_NGHI), don_vi, tu, den,
                            self.cai_dat, hom_nay or date.today())
