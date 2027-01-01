"""Trạm đăng ký bằng điện thoại: máy tính mở một trang nhỏ trong mạng Wi-Fi nội bộ, không cần Internet.

Mặc định TẮT, chỉ chạy khi cán bộ bấm mở và tự tắt khi đóng phần mềm. Phần mềm chỉ nhận kết nối trong mạng nội bộ, không
gọi ra ngoài. Địa chỉ có mã ngẫu nhiên, đổi mỗi lần mở. Người đăng ký phải nhập đúng mã quân nhân và năm sinh; trang chỉ
hiện thông tin của chính người đó. Mọi đơn đều vào hàng chờ duyệt như đăng ký trên máy.
"""

from __future__ import annotations

import html
import ipaddress
import secrets
import socket
import threading
import time
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Callable
from urllib.parse import parse_qs

from dangkynghiphep.du_lieu.kho import Kho
from dangkynghiphep.nghiep_vu import danh_muc
from dangkynghiphep.nghiep_vu.thoi_gian import khoang

_TOI_DA = 8 * 1024
_SAI_TOI_DA, _KHOA_GIAY = 8, 600


def dia_chi_noi_bo() -> str:
    """Địa chỉ của máy trong mạng nội bộ; rỗng nếu chưa nối mạng nào. Không gửi gói tin nào ra ngoài."""
    ung_vien = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))        # UDP: chỉ hỏi hệ điều hành sẽ dùng địa chỉ nào
            ung_vien.append(s.getsockname()[0])
        except OSError:
            pass
    try:
        ung_vien += socket.gethostbyname_ex(socket.gethostname())[2]
    except OSError:
        pass
    return next((d for d in ung_vien if noi_bo(d)), "")


def noi_bo(dia_chi: str) -> bool:
    a = ipaddress.ip_address(dia_chi)
    return a.is_private and not a.is_loopback and not a.is_unspecified


class TramDienThoai:
    def __init__(self, duong_dan_so, khi_co_don: Callable[[int], None]):
        self._duong_dan, self._khi_co_don = duong_dan_so, khi_co_don
        self._may: ThreadingHTTPServer | None = None
        self.ma = ""
        self.sai: dict[str, list[float]] = {}
        self.khoa = threading.Lock()

    @property
    def dang_mo(self) -> bool:
        return self._may is not None

    def mo(self, dia_chi: str | None = None, cong: int = 8765) -> str:
        """Mở trạm, trả đường dẫn để in thành mã QR."""
        self.tat()
        dia_chi = dia_chi or dia_chi_noi_bo()
        if not dia_chi:
            raise ValueError("Máy tính chưa nối mạng Wi-Fi hoặc mạng nội bộ nào. Hãy nối máy với bộ phát Wi-Fi của đơn vị "
                             "(không cần có Internet) rồi mở lại.")
        self.ma = secrets.token_urlsafe(6)
        lop = type("Trang", (_Trang,), {"tram": self})
        for c in (cong, 0):                         # cổng quen đang bận thì lấy cổng bất kỳ
            try:
                self._may = ThreadingHTTPServer((dia_chi, c), lop)
                break
            except OSError:
                continue
        else:
            raise ValueError("Không mở được trạm đăng ký. Hãy khởi động lại máy rồi thử lại.")
        self._may.daemon_threads = True
        threading.Thread(target=self._may.serve_forever, daemon=True).start()
        return f"http://{dia_chi}:{self._may.server_address[1]}/{self.ma}"

    def tat(self) -> None:
        if self._may:
            self._may.shutdown()
            self._may.server_close()
            self._may = None

    def bi_khoa(self, dia_chi: str) -> bool:
        with self.khoa:
            gan = [t for t in self.sai.get(dia_chi, []) if time.monotonic() - t < _KHOA_GIAY]
            self.sai[dia_chi] = gan
            return len(gan) >= _SAI_TOI_DA

    def ghi_sai(self, dia_chi: str) -> None:
        with self.khoa:
            self.sai.setdefault(dia_chi, []).append(time.monotonic())


_KHUNG = """<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Đăng ký nghỉ</title><style>
*{box-sizing:border-box}body{margin:0;background:#EEF1F6;color:#161C2D;font:17px/1.5 system-ui,Roboto,sans-serif}
header{background:#2F4BE0;color:#fff;padding:22px 20px 46px}header b{font-size:22px;display:block}
main{max-width:520px;margin:-26px auto 40px;padding:0 14px}section{background:#fff;border-radius:16px;padding:18px;margin-bottom:14px}
label{display:block;font-weight:600;margin:14px 0 5px;font-size:15px}label:first-child{margin-top:0}
input,select,textarea{width:100%;font:inherit;padding:12px;border:1px solid #C6CEDA;border-radius:11px;background:#fff;color:inherit}
input:focus,select:focus,textarea:focus{outline:2px solid #2F4BE0;border-color:#2F4BE0}.doi{margin-top:14px;display:grid;grid-template-columns:1fr 1fr;gap:10px}
.doi>div{min-width:0}.chon{display:grid;gap:8px}.chon label{display:flex;gap:10px;align-items:center;margin:0;padding:12px;border:1px solid #C6CEDA;border-radius:11px}
.chon input{width:20px;height:20px;flex:none}.chon small{display:block;font-weight:400;color:#55607A}
.chon label:has(:checked){border-color:#2F4BE0;background:#F1F4FF}
button{width:100%;margin-top:18px;padding:15px;border:0;border-radius:12px;background:#2F4BE0;color:#fff;font:inherit;font-weight:700}
.loi{background:#FDE6E8;color:#A32430;padding:12px 14px;border-radius:11px;margin-bottom:14px}.nhe{color:#55607A;font-size:15px;margin:4px 0}
.xong{font-size:22px;font-weight:700;color:#1F7A4D}h2{font-size:17px;margin:0 0 8px}</style></head><body>
<header><b>Đăng ký nghỉ phép, tranh thủ</b>%DON_VI%</header><main>%THAN%</main></body></html>"""


class _Trang(BaseHTTPRequestHandler):
    tram: TramDienThoai
    timeout = 15
    server_version, sys_version = "SoNghiPhep", ""

    def log_message(self, *_a) -> None:
        """Không ghi nhật ký truy cập."""

    def _gui(self, than: str, ma: int = 200) -> None:
        kho = Kho(self.tram._duong_dan)
        try:
            ten = html.escape(kho.cai_dat.ten_don_vi)
        finally:
            kho.dong()
        noi_dung = _KHUNG.replace("%DON_VI%", ten).replace("%THAN%", than).encode("utf-8")
        self.send_response(ma)
        for k, v in (("Content-Type", "text/html; charset=utf-8"), ("Content-Length", str(len(noi_dung))),
                     ("Cache-Control", "no-store"), ("Referrer-Policy", "no-referrer"), ("X-Frame-Options", "DENY"),
                     ("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; form-action 'self'")):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(noi_dung)

    def _dung_dia_chi(self) -> bool:
        if secrets.compare_digest(self.path.strip("/").encode(), self.tram.ma.encode()):
            return True
        self._gui("<section>Mã QR này không còn dùng được. Hãy quét lại mã đang hiện trên máy tính.</section>", 404)
        return False

    def do_GET(self) -> None:  # noqa: N802
        if self._dung_dia_chi():
            self._gui(self._form_vao())

    def do_POST(self) -> None:  # noqa: N802
        if not self._dung_dia_chi():
            return
        try:
            dai = int(self.headers.get("Content-Length", 0))
        except ValueError:
            dai = -1
        if not 0 <= dai <= _TOI_DA:
            self.close_connection = True
            self._gui("<section>Nội dung quá dài.</section>", 413)
            return
        o = {k: v[0] for k, v in parse_qs(self.rfile.read(dai).decode("utf-8", "replace")).items()}
        may = self.client_address[0]
        if self.tram.bi_khoa(may):
            self._gui("<section>Đã nhập sai nhiều lần. Hãy thử lại sau 10 phút.</section>", 429)
            return
        kho = Kho(self.tram._duong_dan)
        try:
            qn = kho.quan_nhan_theo_ma(o.get("ma", "")[:12])
            if not qn or not qn["nam_sinh"] or str(qn["nam_sinh"]) != o.get("nam_sinh", "").strip():
                self.tram.ghi_sai(may)
                self._gui(self._form_vao("Mã quân nhân hoặc năm sinh chưa đúng. Mã in trên thẻ, ví dụ QN0012.", o))
            elif "loai" not in o:
                self._gui(self._form_don(kho, qn, o))
            else:
                self._dang_ky(kho, qn, o)
        finally:
            kho.dong()

    def _dang_ky(self, kho: Kho, qn: dict, o: dict) -> None:
        try:
            try:
                tu, den = date.fromisoformat(o.get("tu_ngay", "")), date.fromisoformat(o.get("den_ngay", ""))
            except ValueError:
                raise ValueError("Hãy chọn ngày đi và ngày về.") from None
            gio = [o.get(k, "") for k in ("gio_di", "gio_ve")]
            try:
                gio = [time.strftime("%H:%M", time.strptime(g, "%H:%M")) for g in gio]
            except ValueError:
                raise ValueError("Hãy chọn giờ đi và giờ về.") from None
            if tu < date.today():
                raise ValueError("Ngày đi đã qua. Hãy chọn lại.")
            don_id = kho.dang_ky({
                "quan_nhan_id": qn["id"], "loai": o["loai"], "tu_ngay": tu, "den_ngay": den, "gio_di": gio[0], "gio_ve": gio[1],
                "ngay_duong": int(o["ngay_duong"]) if o.get("ngay_duong") in ("1", "2", "3", "4") else 0,
                "noi_nghi": o.get("noi_nghi", ""), "ly_do": o.get("ly_do", ""), "so_dien_thoai": qn["so_dien_thoai"],
                "phuong_tien": o["phuong_tien"] if o.get("phuong_tien") in danh_muc.PHUONG_TIEN else "",
                "cach_dang_ky": "dien_thoai"})
        except ValueError as loi:
            self._gui(self._form_don(kho, qn, o, str(loi)))
            return
        d = kho.don(don_id)
        self._gui(f"<section><div class=xong>Đã gửi đơn</div><p>{danh_muc.LOAI_NGHI[d['loai']]} "
                  f"{khoang(d['tu_ngay'], d['den_ngay'])}, số giấy <b>{d['ma']}</b>.</p><p class=nhe>Đơn đang chờ chỉ huy xem xét. "
                  "Chỉ rời đơn vị khi đã có giấy nghỉ.</p></section>")
        self.tram._khi_co_don(don_id)

    def _form_vao(self, loi: str = "", o: dict | None = None) -> str:
        e = lambda k: html.escape((o or {}).get(k, ""), True)  # noqa: E731
        return ((f"<div class=loi>{html.escape(loi)}</div>" if loi else "") + f"""<section><form method=post>
<label for=ma>Mã quân nhân</label><input id=ma name=ma required autocapitalize=characters autocomplete=off placeholder="Ví dụ QN0012" value="{e('ma')}">
<label for=ns>Năm sinh</label><input id=ns name=nam_sinh required inputmode=numeric pattern="[0-9]{{4}}" placeholder="Ví dụ 1995">
<button>Tiếp tục</button></form></section>""")

    def _form_don(self, kho: Kho, qn: dict, o: dict, loi: str = "") -> str:
        e = lambda k, m="": html.escape(o.get(k) or m, True)  # noqa: E731
        hom_nay = date.today()
        p = kho.phep_nam(qn, hom_nay.year)
        loai = o.get("loai", "tranh_thu")
        chon = "".join(f"<label><input type=radio name=loai value={k} {'checked' if k == loai else ''}><span>{v}"
                       f"<small>{danh_muc.MO_TA_LOAI[k]}</small></span></label>" for k, v in danh_muc.LOAI_NGHI.items())
        pt = "".join(f"<option {'selected' if v == o.get('phuong_tien') else ''}>{v}</option>" for v in danh_muc.PHUONG_TIEN)
        duong = "".join(f"<option {'selected' if str(i) == o.get('ngay_duong') else ''}>{i}</option>" for i in range(5))
        don = "".join(f"<p class=nhe><b>{d['ma']}</b> {danh_muc.LOAI_NGHI[d['loai']]}, {khoang(d['tu_ngay'], d['den_ngay'])}: "
                      f"{danh_muc.ten_trang_thai(d['trang_thai'], kho.cai_dat.cap)}</p>"
                      for d in kho.cac_don(quan_nhan_id=qn["id"])[:3])
        thu6 = hom_nay + timedelta((4 - hom_nay.weekday()) % 7 or 7)
        return (f"<div class=loi>{html.escape(loi)}</div>" if loi else "") + f"""<section><h2>{html.escape(qn['ho_ten'])}</h2>
<p class=nhe>{html.escape(qn['don_vi'])}. Còn {p['con']} ngày phép năm {p['nam']}.</p>{don}</section>
<section><form method=post><input type=hidden name=ma value="{html.escape(qn['ma'], True)}"><input type=hidden name=nam_sinh value="{qn['nam_sinh']}">
<div class=chon>{chon}</div>
<div class=doi><div><label for=a>Ngày đi</label><input id=a type=date name=tu_ngay required min="{hom_nay}" value="{e('tu_ngay', str(thu6))}"></div>
<div><label for=b>Giờ đi</label><input id=b type=time name=gio_di required value="{e('gio_di', '17:00')}"></div>
<div><label for=c>Ngày về</label><input id=c type=date name=den_ngay required min="{hom_nay}" value="{e('den_ngay', str(thu6 + timedelta(2)))}"></div>
<div><label for=d>Giờ về</label><input id=d type=time name=gio_ve required value="{e('gio_ve', '18:00')}"></div></div>
<label for=g>Nơi nghỉ</label><input id=g name=noi_nghi required maxlength=200 value="{e('noi_nghi', qn['que_quan'])}">
<label for=h>Lý do</label><input id=h name=ly_do required maxlength=300 value="{e('ly_do', 'Thăm gia đình')}">
<div class=doi><div><label for=i>Đi bằng</label><select id=i name=phuong_tien>{pt}</select></div>
<div><label for=k>Số ngày đi đường</label><select id=k name=ngay_duong>{duong}</select></div></div>
<button>Gửi đơn</button></form></section>"""
