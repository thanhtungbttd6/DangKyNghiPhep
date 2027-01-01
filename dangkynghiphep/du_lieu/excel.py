"""Nhập danh sách quân nhân từ Excel và tạo file mẫu để điền."""

from __future__ import annotations

from pathlib import Path

from dangkynghiphep.nghiep_vu.danh_muc import CAP_BAC
from dangkynghiphep.nghiep_vu.thoi_gian import doc_thang
from dangkynghiphep.nghiep_vu.van_ban import gop_khoang_trang, khoa_so_khop

COT = [("Họ và tên", 26), ("Cấp bậc", 13), ("Chức vụ", 24), ("Đơn vị", 20), ("Loại", 12), ("Năm sinh", 10),
       ("Nhập ngũ", 11), ("Quê quán", 24), ("Số điện thoại", 15), ("Cộng thêm ngày phép", 14)]
# tên cột gặp trong file của đơn vị → trường
_NHAN_COT = {
    "ho va ten": "ho_ten", "ho ten": "ho_ten", "cap bac": "cap_bac", "chuc vu": "chuc_vu", "don vi": "don_vi",
    "loai": "loai", "doi tuong": "loai", "nam sinh": "nam_sinh", "nhap ngu": "nhap_ngu", "que quan": "que_quan",
    "so dien thoai": "so_dien_thoai", "sdt": "so_dien_thoai", "dien thoai": "so_dien_thoai",
    "cong them ngay phep": "cong_them", "cong them": "cong_them",
}


def tao_bieu_mau(duong_dan: Path | str, don_vi: list[str]) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    so = Workbook()
    t = so.active
    t.title = "Danh sách"
    t["A1"] = "DANH SÁCH SĨ QUAN, QUÂN NHÂN CHUYÊN NGHIỆP"
    t["A1"].font = Font(name="Times New Roman", size=14, bold=True)
    t["A2"] = "Mỗi đồng chí một dòng, điền từ dòng 4. Bắt buộc có họ tên và đơn vị, các cột khác có thể bổ sung sau."
    t["A2"].font = Font(name="Times New Roman", size=11, italic=True)
    for i, (ten, rong) in enumerate(COT, 1):
        o = t.cell(3, i, ten)
        o.font = Font(name="Times New Roman", size=12, bold=True, color="FFFFFF")
        o.fill = PatternFill("solid", fgColor="2F4BE0")
        o.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        t.column_dimensions[get_column_letter(i)].width = rong
    for hang in range(4, 204):
        for cot in (7, 9):                  # giữ số 0 đầu, không tự đổi 09/2015 thành ngày
            t.cell(hang, cot).number_format = "@"
    for cot, ds in (("B", CAP_BAC), ("D", don_vi), ("E", ["Sĩ quan", "QNCN"]), ("J", ["0", "5", "10"])):
        chuoi = ",".join(ds)
        if ds and len(chuoi) < 250 and not any("," in d for d in ds):
            dv = DataValidation(type="list", formula1=f'"{chuoi}"', allow_blank=True)
            dv.showErrorMessage = False
            dv.add(f"{cot}4:{cot}203")
            t.add_data_validation(dv)
    t.freeze_panes = "A4"
    so.save(duong_dan)


def doc_danh_sach(duong_dan: Path | str, don_vi: list[dict], da_co: list[dict]) -> tuple[list[dict], list[str]]:
    """Trả (các đồng chí nhập được, các dòng bỏ qua kèm lý do)."""
    from openpyxl import load_workbook

    duong_dan = Path(duong_dan)
    if duong_dan.suffix.lower() not in (".xlsx", ".xlsm"):
        raise ValueError("Phần mềm đọc file Excel đuôi .xlsx. Hãy mở file bằng Excel, chọn Lưu thành (Save As) dạng .xlsx.")
    try:
        so = load_workbook(duong_dan, read_only=True, data_only=True)
    except Exception as loi:  # noqa: BLE001 – openpyxl ném nhiều loại lỗi
        raise ValueError("Không mở được file này. File có đang đặt mật khẩu hoặc bị hỏng không?") from loi
    try:
        hang = [list(h) for h in so.worksheets[0].iter_rows(values_only=True)]
    finally:
        so.close()
    for dau, h in enumerate(hang[:15]):  # noqa: B007
        cot = {_NHAN_COT[k]: i for i, o in enumerate(h) if (k := khoa_so_khop(o)) in _NHAN_COT}
        if "ho_ten" in cot and "don_vi" in cot:
            break
    else:
        raise ValueError("Không tìm thấy cột “Họ và tên” và “Đơn vị”. Hãy dùng file mẫu của phần mềm.")
    tim_dv = {khoa_so_khop(v[k]): v for v in don_vi for k in ("ten", "ky_hieu") if v[k]}
    trung = {(khoa_so_khop(q["ho_ten"]), q["don_vi_id"], q["nam_sinh"]) for q in da_co}
    tot, loi = [], []
    for so_dong, h in enumerate(hang[dau + 1:], dau + 2):
        q = {k: (h[i] if i < len(h) else None) for k, i in cot.items()}
        ten = gop_khoang_trang(q["ho_ten"])
        if not ten:
            continue
        try:
            v = tim_dv.get(khoa_so_khop(q["don_vi"]))
            if not v:
                raise ValueError(f"chưa có đơn vị “{gop_khoang_trang(q['don_vi'])}” trong phần mềm")
            nam = gop_khoang_trang(q.get("nam_sinh")).split(".")[0]
            if nam and not nam.isdigit():
                raise ValueError(f"năm sinh “{nam}” chưa đúng")
            cong = gop_khoang_trang(q.get("cong_them")).split(".")[0] or "0"
            if cong not in ("0", "5", "10"):
                raise ValueError("ngày phép cộng thêm chỉ nhận 0, 5 hoặc 10")
            dong = {"ho_ten": ten, "don_vi_id": v["id"], "don_vi": v["ten"], "nam_sinh": int(nam) if nam else None,
                    "nhap_ngu": doc_thang(q.get("nhap_ngu")), "cong_them": int(cong),
                    "loai": "qncn" if khoa_so_khop(q.get("loai")) in ("qncn", "quan nhan chuyen nghiep") else "si_quan",
                    **{k: gop_khoang_trang(q.get(k)) for k in ("cap_bac", "chuc_vu", "que_quan", "so_dien_thoai")}}
            khoa = (khoa_so_khop(ten), v["id"], dong["nam_sinh"])
            if khoa in trung:
                raise ValueError("đã có trong danh sách")
            trung.add(khoa)
            tot.append(dong)
        except ValueError as e:
            loi.append(f"Dòng {so_dong}, {ten}: {e}.".replace("..", "."))
    return tot, loi
