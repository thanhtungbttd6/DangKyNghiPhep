# Phân tích yêu cầu

## Ai dùng, dùng để làm gì

Một người dùng, trên một máy: **người duyệt**. Việc đăng ký do người duyệt nhập tay. Phần mềm trả lời ba câu hỏi:

| Câu hỏi | Ở màn nào |
|---|---|
| Hôm nay ai vắng, ai sắp hết hạn, ai quá hạn? | Tổng quan, Cảnh báo, thông báo góc màn hình |
| Ai còn bao nhiêu ngày phép, cuối năm ai chưa nghỉ hết? | Cảnh báo, Quân nhân, Thống kê |
| Tháng, quý, năm đã nghỉ bao nhiêu? | Thống kê, xuất Word, Excel |

Bản 0.1 có đăng ký qua điện thoại, mã QR, duyệt nhiều cấp, mã PIN. Chủ dự án chạy thử thấy bất tiện (phải chung Wi-Fi, ở xa không
dùng được) nên bản 0.2 bỏ hết các phần này.

## Một đợt nghỉ

```
Ghi vào sổ → Sắp nghỉ → (đến giờ đi, tự chuyển) → Đang nghỉ → Ghi đã về → Đã về
```

- Nhập đợt đang diễn ra thì vào thẳng Đang nghỉ; đợt đã qua thì ghi luôn là đã về đúng hẹn.
- Sửa, gia hạn được khi chưa về. Huỷ được khi chưa về. Bấm nhầm thì quay lại. Mọi việc ghi ở Diễn biến.
- Đơn còn chờ duyệt từ bản 0.1 hiện là “Chưa duyệt”, mở ra để đồng ý hoặc huỷ.

## Khi nhập phần mềm xem những gì

| Không cho ghi | Chỉ nhắc |
|---|---|
| Ngày về trước ngày đi, trùng đợt khác của chính người đó | Đơn vị vắng vượt mức (mặc định 25%) |
| Quá số ngày phép còn lại | Cả chỉ huy trưởng và phó cùng vắng |
| Phép đặc biệt quá 10 ngày một lần | Tranh thủ dài hoặc nhiều hơn mức đặt trong Cài đặt |

## Căn cứ

Thông tư 56/2025/TT-BQP (thay quy định cũ từ 01/7/2025): số ngày phép, ngày cộng thêm, phép đặc biệt, ngày đi đường, cấp
giải quyết. Thông tư không nêu “nghỉ tranh thủ” và không ghi rõ cách tính Thứ Bảy, Chủ nhật, nên hai điểm này để đơn vị tự đặt.
Thông tư cũng không quy định hạn nghỉ hết phép năm hay chuyển phép sang năm sau (tra ngày 02/01/2027), nên phần mềm lấy mốc 31/12 và cho
chọn tháng bắt đầu nhắc.

## Học từ các phần mềm trước

- Quản lý gọi điện thoại: hai sổ thật và mẫu tách riêng, nhập Excel có xem trước, xuất Word đúng thể thức.
- Chế độ ngày tuần: màn tổng quan trả lời ngay “hôm nay thế nào”.
- Nhận thức chính trị: ảnh minh hoạ tự vẽ, lời trên màn hình ngắn và thân thiện.
