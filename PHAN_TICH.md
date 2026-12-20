# Phân tích và thiết kế: thiết bị dùng chung

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| shared_devices | logins: list các tuple (str, str); limit: int | dict {thiết bị (str): list tài khoản (str)} | Bẫy 1, 2: đăng nhập lại và viết khác kiểu được gộp thành một. Bẫy 4: limit < 2 thì ValueError("Ngưỡng phải từ 2 trở lên"); logins rỗng thì {} |
| suspicious_accounts | giống trên | list tài khoản (str), không trùng | Bẫy 3: tài khoản ở nhiều thiết bị chỉ xuất hiện một lần. Bẫy 4: limit sai thì báo lỗi; logins rỗng thì [] |
| alert_lines | giống trên | list dòng str, mỗi thiết bị đáng ngờ một dòng | Không có thiết bị đáng ngờ hoặc logins rỗng thì ["Không có thiết bị đáng ngờ"]; limit sai thì báo lỗi |

## 2. Chạy tay shared_devices(logins, 3)

Sau chuẩn hóa. seen_pairs là tập các cặp đã gặp, accounts_of là dict thiết bị -> list tài khoản.

| Lượt | Cặp đã gặp (thêm mới) | Tài khoản theo thiết bị |
|---|---|---|
| 1 | (KH001, DEV-A1) | A1: [KH001] |
| 2 | (KH002, DEV-B7) | A1: [KH001]; B7: [KH002] |
| 3 | (KH003, DEV-A1) | A1: [KH001, KH003]; B7: [KH002] |
| 4 | không thêm (cặp KH001, DEV-A1 đã có) | không đổi |
| 5 | (KH004, DEV-A1) | A1: [KH001, KH003, KH004]; B7: [KH002] |
| 6 | (KH005, DEV-C3) | thêm C3: [KH005] |
| 7 | (KH002, DEV-C3) | C3: [KH005, KH002] |
| 8 | (KH006, DEV-B7) | B7: [KH002, KH006] |
| 9 | (KH005, DEV-B7) | B7: [KH002, KH006, KH005] |

Giữ thiết bị có ít nhất 3 tài khoản: DEV-A1 và DEV-B7 (DEV-C3 chỉ có 2 nên bị loại).

## 3. Khóa tuple và kiểm tra đăng nhập lại

Dùng set các cặp (tài khoản, thiết bị). Muốn biết tài khoản đã được tính trên thiết bị chưa thì kiểm tra pair in seen_pairs, trung bình O(1) nhờ băm.

Khóa là tuple vì set và dict chỉ nhận khóa hashable. Tuple bất biến nên giá trị băm không đổi. List là mutable nên không hashable, đưa vào set sẽ báo TypeError.

## 4. So sánh list và set các cặp

Với một thiết bị có m tài khoản:
- account in accounts_of[device] (list) phải duyệt tuần tự, tốn O(m).
- pair in seen_pairs (set) tốn O(1) trung bình, không phụ thuộc m.

Với N lượt đăng nhập, cách list tệ nhất là O(N·m). Nếu một thiết bị bị nhiều tài khoản dùng chung (đúng loại ta cần bắt) thì m rất lớn và chậm. Cách set luôn là O(N).

## 5. Vị trí kiểm tra limit

Kiểm tra ở đầu hàm vì:
- Ngưỡng sai phải báo lỗi dù nhật ký rỗng (bẫy 4). Nếu kiểm tra sau vòng lặp hoặc sau khi thấy logins rỗng thì có thể trả kết quả thay vì lỗi.
- Báo lỗi sớm, không tốn O(N) để xử lý một đầu vào đã biết là sai.
- Vì khóa ưu đãi ảnh hưởng khách thật, không được trả kết quả dựa trên ngưỡng không hợp lệ.
- suspicious_accounts và alert_lines gọi shared_devices nên kiểm tra này áp dụng cho cả ba hàm.

## 6. Bộ dữ liệu thử

KB = nhật ký của kịch bản chạy thử (9 lượt).

| Đầu vào | Kết quả mong đợi (tính tay) | Kết quả chạy thật |
|---|---|---|
| shared_devices(KB, 3) | {"DEV-A1": ["KH001","KH003","KH004"], "DEV-B7": ["KH002","KH006","KH005"]} | (điền sau khi chạy) |
| Bẫy 1: [("KH001","D1")]*3, limit 2 | {} | (điền sau khi chạy) |
| Bẫy 2: [("kh006","dev-a1"),("KH006"," DEV-A1"),("KH007","DEV-A1")], limit 2 | {"DEV-A1": ["KH006","KH007"]} | (điền sau khi chạy) |
| Bẫy 3: suspicious_accounts(KB, 2) | ["KH001","KH003","KH004","KH002","KH006","KH005"] (KH002, KH005 chỉ một lần) | (điền sau khi chạy) |
| Bẫy 4a: limit = 1, 0, -3 | ValueError: Ngưỡng phải từ 2 trở lên | (điền sau khi chạy) |
| Bẫy 4b: logins = [], limit 2 | {}, [], ["Không có thiết bị đáng ngờ"] | (điền sau khi chạy) |
| Bẫy 5: 400.000 lượt trên 50.000 thiết bị | chạy xong dưới 3 giây | (điền sau khi chạy) |

## 7. Độ phức tạp

N = số lượt đăng nhập, D = số thiết bị, A = tổng số tài khoản trong các thiết bị đáng ngờ (A ≤ N).

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| normalize | O(độ dài chuỗi), coi là O(1) vì mã ngắn | O(1) |
| shared_devices | O(N) trung bình: mỗi lượt thao tác set/dict O(1), rồi duyệt D thiết bị | O(N): seen_pairs và accounts_of chứa tối đa N cặp |
| suspicious_accounts | O(N) trung bình: gọi shared_devices rồi duyệt A tài khoản với set O(1) | O(N) |
| alert_lines | O(N) trung bình: gọi shared_devices rồi duyệt A tài khoản để nối chuỗi | O(N) |