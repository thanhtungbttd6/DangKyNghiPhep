# Sổ nghỉ phép

Phần mềm ghi sổ, nhắc hạn và thống kê **nghỉ phép, nghỉ tranh thủ** của sĩ quan, quân nhân chuyên nghiệp,
dùng ở cấp tiểu đoàn, đại đội. Chạy trên máy tính Windows, **không cần Internet** khi sử dụng.

![Màn Tổng quan](docs/anh/01-tong-quan.png)

## Chạy thử trong VS Code

Cần có [Python 3.13 bản 64-bit](https://www.python.org/downloads/windows/) (khi cài nhớ đánh dấu **Add python.exe to PATH**)
và [Git](https://git-scm.com/download/win).

1. Mở Terminal trong VS Code, chạy:

   ```powershell
   git clone https://github.com/thanhtungbttd6/DangKyNghiPhep.git
   cd DangKyNghiPhep
   .\chay.bat
   ```

2. Lần đầu máy tự tải thư viện, cần có mạng. Những lần sau chỉ cần bấm đúp **`chay.bat`**, không cần mạng.
3. Muốn chạy bằng phím **F5**: mở thư mục `DangKyNghiPhep` trong VS Code, chọn “Chạy phần mềm”.
4. Lấy bản mới sau mỗi lần chỉnh sửa: `git pull` rồi chạy lại `.\chay.bat`. Dữ liệu đã nhập vẫn giữ nguyên.

Phần mềm mở lần đầu với **dữ liệu mẫu**: 33 đồng chí tên giả, có sẵn người đang nghỉ, người sắp hết hạn, người quá hạn.

## Dùng hằng ngày

Chỉ một người (người duyệt) dùng, trên một máy. Đồng chí xin nghỉ báo qua điện thoại, giấy hay gặp trực tiếp đều được.

1. **Nhập đợt nghỉ**: gõ tên, chọn loại, chọn ngày, bấm **Ghi vào sổ**. Ghi xong là đã duyệt. Trước khi ghi, phần mềm xem giúp còn
   đủ ngày phép không, có trùng đợt khác không, đơn vị có vắng quá đông không.
2. Đến giờ đi, phần mềm tự chuyển sang **Đang nghỉ**.
3. Đồng chí trở về, bấm **Ghi đã về**. Xin thêm ngày thì mở đợt nghỉ, bấm **Sửa, gia hạn**.

Cần giấy thì mở đợt nghỉ, bấm **In giấy nghỉ**. Bấm nhầm thì mở ra chọn **Bấm nhầm, quay lại**. Đợt nghỉ cũ cũng nhập được, phần
mềm tự ghi là đã về.

## Phần mềm nhắc những gì

| Nhắc | Khi nào |
|---|---|
| Quá hạn chưa về | Ngay khi quá giờ hẹn trên giấy |
| Sắp hết hạn nghỉ | Trước ngày về 2 ngày |
| Đơn vị sắp vắng đông | Trong những ngày tới có lúc vắng quá 25%, hoặc không còn chỉ huy ở lại |
| Còn phép, sắp hết năm | Từ tháng 10, liệt kê từng người còn phép và số ngày còn lại |
| Sắp đi nghỉ | Trước ngày đi |

Các mốc này đổi được ở **Cài đặt**, phần Nhắc việc. Khi có người hết hạn, Windows hiện thông báo ở góc màn hình, kể cả lúc phần
mềm đang thu nhỏ. Phần mềm đã đóng thì không báo được, nên sáng đến hãy mở sẵn.

| | |
|---|---|
| ![Nhập đợt nghỉ](docs/anh/02-dang-ky.png) | ![Cảnh báo](docs/anh/03-canh-bao.png) |
| ![Lịch tháng](docs/anh/04b-lich-thang.png) | ![Thống kê](docs/anh/06-thong-ke.png) |

## Bắt đầu dùng thật

1. Bấm biểu tượng hình trụ nhỏ ở góc dưới bên trái để sang **dữ liệu thật**. Sổ này trống hoàn toàn, tách riêng với dữ liệu mẫu.
2. **Cài đặt**: ghi tên đơn vị, thêm các đại đội.
3. **Quân nhân**: bấm **Nhập từ Excel**, lấy file mẫu, điền rồi chọn lại file. Hoặc thêm từng người.
4. Mỗi tuần vào Cài đặt bấm **Sao lưu ra file**, cất file ở USB của đơn vị.

Dữ liệu nằm trong thư mục `du-lieu` trên máy, không tự đưa lên GitHub. File dữ liệu **không đặt mật khẩu**,
nên máy cần có mật khẩu đăng nhập và được quản lý theo quy định bảo mật.

## Cách tính ngày phép

Theo [Thông tư 56/2025/TT-BQP](https://vbpl.vn), hiệu lực từ 01/7/2025. Các con số chỉnh được ở màn Cài đặt.

- Dưới 15 năm công tác 20 ngày, từ 15 năm 25 ngày, từ 25 năm 30 ngày. Đóng quân xa cộng 5 hoặc 10 ngày.
- Phép đặc biệt mỗi lần không quá 10 ngày, không trừ phép năm. Ngày đi đường không tính vào phép.
- Hạn nghỉ hết phép năm: phần mềm lấy 31/12. Thông tư không ghi hạn này và không nói chuyển phép sang năm sau, đơn vị có hướng dẫn
  riêng thì làm theo hướng dẫn đó.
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
