# CLAUDE.md: hướng dẫn làm việc với mã nguồn

Đọc hết trước khi sửa. File này thay cho việc đọc lại toàn bộ mã.

## 1. Dự án

**Sổ nghỉ phép**: phần mềm máy tính (Windows, PySide6, SQLite) ghi sổ, nhắc hạn, thống kê nghỉ phép và nghỉ tranh thủ
của sĩ quan, QNCN cấp tiểu đoàn trở xuống. **Một người dùng (người duyệt), một máy, nhập tay**: không thêm lại đăng ký từ xa, duyệt
nhiều cấp, mã QR nếu chủ dự án không yêu cầu. Phân tích: `docs/01-phan-tich.md`. Việc đã làm, sẽ làm: `docs/02-ke-hoach.md`.
Chủ dự án không rành kỹ thuật, trả lời bằng **tiếng Việt**, dễ hiểu; chỉ làm việc được yêu cầu.

## 2. Ràng buộc bắt buộc

1. **Không gọi ra Internet**: không telemetry, tự cập nhật, tải phông, API, dịch vụ AI. Không mở cổng mạng.
2. **Không đưa dữ liệu thật lên git** (kho mã công khai): `du-lieu/`, `*.db`, file Word / Excel / PDF. Dữ liệu mẫu chỉ dùng tên,
   số điện thoại giả (đầu 0900).
3. **Sổ thật mới phải trống hoàn toàn.** Không bao giờ chép dữ liệu giữa sổ thật và sổ mẫu.
4. Gói mới: ghim phiên bản và ghi lý do trong `requirements.txt`.
5. Lời trên màn hình viết cho cán bộ: ngắn, không thuật ngữ kỹ thuật, không ghi chú kiểu “chạy offline trên máy này”.

## 3. Lệnh

```bash
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt   # Windows: chay.bat làm thay
python -m dangkynghiphep [--du-lieu-mau | --du-lieu-mau-moi | --du-lieu-that]
python -m pytest -q
python -m dangkynghiphep.cong_cu.chup_giao_dien [thư mục] [rộng] [cao]    # mặc định vào anh-giao-dien/
ruff check .                                                              # nếu có cài ruff
```

Linux không màn hình: `QT_QPA_PLATFORM=offscreen`, có thể cần `apt-get install libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3`.
Biến `NGHIPHEP_THU_MUC_DU_LIEU` đổi thư mục dữ liệu, `NGHIPHEP_TAT_AM_THANH=1` tắt tiếng.

## 4. Cấu trúc

Phụ thuộc một chiều: `giao_dien → bao_cao → du_lieu → nghiep_vu` (`bao_cao/giay_in.py` dùng thêm phông, màu của `giao_dien/chu_de.py`).

| Thư mục | Vai trò |
|---|---|
| `nghiep_vu` | Thuần Python, không I/O. `danh_muc` (mã ↔ nhãn), `phep` (`CaiDat`, tiêu chuẩn, `qua_han`), `canh_bao.lap` (mọi cảnh báo, nhóm ở `NHOM`), `kiem_tra.xem_don` (nhận xét chặn / nhắc / tốt), `thong_ke`, `thoi_gian`, `van_ban` |
| `du_lieu` | `kho.Kho` giữ **mọi câu SQL**; `csdl` (bảng, nâng cấp), `so_mau.mo_so("that" / "mau")`, `du_lieu_mau`, `excel` (nhập), `sao_luu` |
| `bao_cao` | `giay_in` (giấy nghỉ A5), `bang_bieu` (Word, Excel) |
| `giao_dien` | `chu_de` (màu, phông, QSS), `thanh_phan`, `hop_thoai`, `hieu_ung`, `do_hoa` (hình tự vẽ), `don_nghi` (dòng đợt nghỉ, hộp chi tiết, ghi về, in), `nhac_viec` (thông báo góc màn hình), `cua_so_chinh` (`PHAN_HE`), `man_hinh/*` |
| `cong_cu` | `chuan_bi` (chay.bat gọi), `chup_giao_dien` |

## 5. Dữ liệu

- Bảng: `thong_tin`, `don_vi`, `quan_nhan`, `don_nghi`, `dien_bien`. Ngày `YYYY-MM-DD`, lúc `YYYY-MM-DDTHH:MM:SS`, nhập ngũ `YYYY-MM`.
- Trạng thái: `da_duyet` (Sắp nghỉ) `→ dang_nghi → da_ve`, cùng `da_huy`. Sổ từ bản 0.1 còn có thể có `cho_don_vi`, `cho_chi_huy`, `cho_cap_tren`,
  `khong_duyet`: vẫn phải đọc được. **Không đổi mã đã lưu.**
- `dang_nghi` tự đặt bởi `Kho.cap_nhat_ngay_di` (gọi khi mở và mỗi phút).
- Đổi trạng thái chỉ qua `Kho.dang_ky / sua_don / dong_y / huy / ghi_ve / quay_lai` để luôn có dòng trong `dien_bien`.
- Số ngày phép còn lại tính lại từ các đơn mỗi lần, không lưu số dư.
- Số hiệu: `QN0012` (người), `P27-0012` (phép), `T27-0012` (tranh thủ).
- Lỗi nghiệp vụ là `ValueError` với lời cho cán bộ; giao diện hiện bằng `bao_loi`.
- Đổi bảng: tăng `PHIEN_BAN_LUOC_DO`, viết bước nâng cấp giữ dữ liệu cũ, thêm test.
- Sổ mẫu luôn sát hôm nay: chưa ai sửa thì tạo lại, đã sửa thì dời ngày.

## 6. Giao diện “Xám & Lam coban”

- Màu chỉ lấy từ `M`, `TONG` trong `chu_de.py`. Lam = nghỉ phép và nút chính; ngọc = tranh thủ; xanh lá = xong; hổ phách = chờ; đỏ = quá hạn, từ chối.
- Mỗi màn một nút chính. Màn mới: kế thừa `ManHinh`, cài `lam_moi()`, thêm vào `PHAN_HE`.
- Dùng lại `nut`, `The`, `Chip`, `nhan`, `truong`, `hang`, `o_bang`, `TrangThaiTrong`, `HopThoai`, `thong_bao`; không dùng `QMessageBox`.
- Biểu tượng Lucide trong `tai_nguyen/bieu_tuong`, không dùng emoji. Cửa sổ nhỏ nhất 1180 × 700, không để chữ bị che.
- Sửa giao diện xong: chụp lại và **xem ảnh** trước khi báo xong.

## 7. Quy ước mã

Tên tiếng Việt không dấu, `snake_case` cho hàm, `PascalCase` cho lớp; chú thích tiếng Việt, ngắn. Enum Qt viết đủ dạng. File dưới khoảng 400 dòng.

## 8. Kiểm thử và quy trình

- `test_nghiep_vu` (cả cảnh báo), `test_kho`, `test_giay_to` (Excel, Word, PDF), `test_giao_dien` (mở mọi màn ở cả hai sổ, đi trọn một đợt nghỉ).
- Hộp thoại `exec()` chờ người bấm: test giao diện đã thay bằng bản tự đồng ý, test mới đặt trong cùng file.
- Mỗi việc một nhánh, một PR. Không bỏ qua test để cho qua. Sửa xong cập nhật `docs/02-ke-hoach.md` và bảng ở mục 4 nếu đổi cấu trúc.
- Căn cứ tính phép là Thông tư 56/2025/TT-BQP. Khi sửa quy tắc, tra lại văn bản còn hiệu lực.
