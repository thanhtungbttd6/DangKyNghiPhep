# Sổ nghỉ phép

Phần mềm đăng ký, xét duyệt, quản lý và thống kê **nghỉ phép, nghỉ tranh thủ** của sĩ quan, quân nhân chuyên nghiệp,
dùng ở cấp tiểu đoàn, đại đội. Chạy trên máy tính Windows, **không cần Internet** khi sử dụng.

![Màn Tổng quan](docs/anh/01-tong-quan.png)

## Chạy thử trong VS Code

Cần có [Python 3.13 bản 64-bit](https://www.python.org/downloads/windows/) (khi cài nhớ đánh dấu **Add python.exe to PATH**)
và [Git](https://git-scm.com/download/win).

1. Mở Terminal trong VS Code, chạy:

   ```powershell
   git clone -b claude/project-thread-4fnhhs https://github.com/thanhtungbttd6/DangKyNghiPhep.git
   cd DangKyNghiPhep
   .\chay.bat
   ```

2. Lần đầu máy tự tải thư viện, cần có mạng. Những lần sau chỉ cần bấm đúp **`chay.bat`**, không cần mạng.
3. Muốn chạy bằng phím **F5**: mở thư mục `DangKyNghiPhep` trong VS Code, chọn “Chạy phần mềm”.
4. Lấy bản mới sau mỗi lần chỉnh sửa: `git pull` rồi chạy lại.

Phần mềm mở lần đầu với **dữ liệu mẫu**: 33 đồng chí tên giả, có sẵn đơn chờ duyệt, người đang nghỉ, người quá hạn.

## Một đợt nghỉ đi qua những bước nào

| Bước | Ai làm | Ở màn nào |
|---|---|---|
| 1. Đăng ký | Người xin nghỉ hoặc trực ban | **Đăng ký nghỉ**, quét thẻ QR, hoặc dùng điện thoại |
| 2. Xét duyệt | Đại đội, rồi tiểu đoàn. Nghỉ phép còn chờ cấp trên phê duyệt | **Xét duyệt** |
| 3. In giấy nghỉ | Trực ban | Bấm vào đơn đã duyệt, chọn **In giấy nghỉ** |
| 4. Ghi giờ đi, giờ về | Trực ban | **Quét mã QR** trên giấy nghỉ |
| 5. Theo dõi, báo cáo | Chỉ huy | **Sổ theo dõi**, **Thống kê** (xuất Word, Excel) |

Khi đăng ký, phần mềm tự xem còn đủ ngày phép không, có trùng đợt khác không, đơn vị có vắng quá đông không, còn chỉ huy ở lại
không. Bấm nhầm bước nào, mở đơn ra chọn **Bấm nhầm, quay lại**.

| | |
|---|---|
| ![Đăng ký nghỉ](docs/anh/02-dang-ky.png) | ![Xét duyệt](docs/anh/03-xet-duyet.png) |
| ![Lịch tháng](docs/anh/04b-lich-thang.png) | ![Quét mã QR](docs/anh/05-quet-ma.png) |
| ![Quân nhân](docs/anh/06-quan-nhan.png) | ![Thống kê](docs/anh/07-thong-ke.png) |

## Dùng mã QR

- **Thẻ cá nhân**: màn Quân nhân, bấm **In thẻ QR** (10 thẻ một trang A4). Quét thẻ là mở ngay đơn đăng ký của người đó.
- **Giấy nghỉ**: mỗi giấy có một mã. Quét lúc đi và lúc về, phần mềm tự ghi giờ.
- **Quét bằng gì**: camera của máy tính, súng quét cắm USB, hoặc gõ mã in dưới hình rồi nhấn Enter.
- **Đăng ký bằng điện thoại**: màn Quét mã QR, bấm **Mở trạm đăng ký**. Điện thoại nối cùng Wi-Fi với máy tính (bộ phát không
  cần có Internet), quét mã trên màn hình, nhập mã quân nhân và năm sinh. Đơn vẫn phải chờ duyệt.
  - Trạm bình thường tắt, chỉ mở khi bấm và tự tắt khi đóng phần mềm.
  - Nếu Windows hỏi về tường lửa, chọn **Cho phép** với mạng riêng (Private).
  - Trang chạy trong mạng nội bộ, không mã hoá đường truyền. Chỉ dùng Wi-Fi có mật khẩu của đơn vị, theo quy định về thiết bị phát sóng.

## Bắt đầu dùng thật

1. Bấm biểu tượng hình trụ nhỏ ở góc dưới bên trái để sang **dữ liệu thật**. Sổ này trống hoàn toàn, tách riêng với dữ liệu mẫu.
2. **Cài đặt**: ghi tên đơn vị, thêm các đại đội, đặt mã PIN cho chỉ huy nếu nhiều người dùng chung máy.
3. **Quân nhân**: bấm **Nhập từ Excel**, lấy file mẫu, điền rồi chọn lại file. Hoặc thêm từng người.
4. Mỗi tuần vào Cài đặt bấm **Sao lưu ra file**, cất file ở USB của đơn vị.

Dữ liệu nằm trong thư mục `du-lieu` trên máy, không tự đưa lên GitHub. File dữ liệu **không đặt mật khẩu**: mã PIN chỉ ngăn bấm
nhầm trong phần mềm, nên máy cần có mật khẩu đăng nhập và được quản lý theo quy định bảo mật.

## Cách tính ngày phép

Theo [Thông tư 56/2025/TT-BQP](https://vbpl.vn), hiệu lực từ 01/7/2025. Các con số chỉnh được ở màn Cài đặt.

- Dưới 15 năm công tác 20 ngày, từ 15 năm 25 ngày, từ 25 năm 30 ngày. Đóng quân xa cộng 5 hoặc 10 ngày.
- Phép đặc biệt mỗi lần không quá 10 ngày, không trừ phép năm. Ngày đi đường không tính vào phép.
- Nghỉ phép do cấp trung đoàn trở lên giải quyết, nên đơn nghỉ phép có thêm bước **Chờ cấp trên**.
- Thứ Bảy, Chủ nhật: mặc định **có** tính vào ngày phép. Đơn vị làm khác thì đổi ở Cài đặt.
- Nghỉ tranh thủ: mức nhắc 3 ngày mỗi lần, 2 lần mỗi tháng là số đặt sẵn để tham khảo, hãy chỉnh theo quy định của đơn vị.

## Máy không có Internet

Trên một máy có mạng (cùng Windows, cùng bản Python), chạy `python -m pip download -r requirements.txt -d thu-vien`.
Chép cả thư mục dự án kèm `thu-vien` sang máy kia rồi bấm đúp `chay.bat`.

## Khi cần sửa phần mềm

```powershell
.\.venv\Scripts\python -m pytest -q                                   # kiểm tra mọi chức năng
.\.venv\Scripts\python -m dangkynghiphep --du-lieu-mau-moi            # tạo lại dữ liệu mẫu
.\.venv\Scripts\python -m dangkynghiphep.cong_cu.chup_giao_dien       # chụp mọi màn hình vào anh-giao-dien
```

Quy ước làm việc ở [CLAUDE.md](CLAUDE.md), phân tích ở [docs/01-phan-tich.md](docs/01-phan-tich.md), việc đã làm và sẽ làm ở
[docs/02-ke-hoach.md](docs/02-ke-hoach.md).

Phông chữ Be Vietnam Pro, Tinos: SIL Open Font License. Biểu tượng Lucide: ISC.
