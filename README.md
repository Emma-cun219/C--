# 📒 Sổ Tay Chi Tiêu Nhóm Sinh Viên

Ứng dụng web viết bằng Python và Streamlit, hỗ trợ nhóm sinh viên ghi chép chi tiêu, theo dõi ngân sách và chia đều các khoản mua chung. Giao diện lấy cảm hứng từ sổ tay Notion, sử dụng tông kem và xanh Matcha cùng avatar chữ cái cho từng thành viên.

## 1. Mục tiêu dự án

- Ghi chép các khoản chi của nhóm một cách rõ ràng.
- Theo dõi hạn mức chi tiêu theo danh mục và tháng.
- Trực quan hóa chi tiêu bằng biểu đồ.
- Hỗ trợ tính toán khoản tiền mỗi thành viên cần hoàn trả khi mua chung.

## 2. Chức năng chính

| Chức năng | Mô tả |
| --- | --- |
| Đăng ký, đăng nhập, đăng xuất | Tạo tài khoản và truy cập ứng dụng trong phiên làm việc. |
| Quản lý thành viên | Thêm thành viên, kiểm tra tên trùng và hiển thị avatar. |
| Nhập chi | Ghi người chi, nội dung, danh mục, số tiền và thời gian. |
| Quản lý danh mục | Thêm danh mục tùy chỉnh và điều chỉnh hạn mức. |
| Lịch sử giao dịch | Xem, sửa, xóa giao dịch và xem nhật ký thay đổi. |
| Báo cáo | Tổng chi theo tháng, danh mục chi nhiều nhất, thanh tiến độ và cảnh báo hạn mức. |
| Biểu đồ | Biểu đồ tròn theo danh mục và biểu đồ cột theo người chi. |
| Chia tiền nhóm | Chia đều hóa đơn, chọn người ứng tiền, loại trừ người không tham gia và lưu kết quả. |

## 3. Công nghệ sử dụng

- **Python 3:** Ngôn ngữ lập trình chính.
- **Streamlit:** Xây dựng giao diện web và quản lý trạng thái phiên (`st.session_state`).
- **Matplotlib:** Vẽ biểu đồ thống kê.
- **datetime:** Lấy thời gian hệ thống và ghi thời điểm giao dịch.
- **HTML/CSS:** Tùy chỉnh giao diện, màu sắc, thẻ thông tin và avatar.

## 4. Cài đặt và chạy ứng dụng

### Yêu cầu

Máy tính có Python 3, pip và trình duyệt web. Sử dụng phiên bản Streamlit hỗ trợ `st.rerun`, `st.toast` và `st.container(border=True)`; mã nguồn không chỉ định phiên bản thư viện cụ thể.

### Bước 1: Chuẩn bị mã nguồn

Đặt `app.py` và `README.md` cùng thư mục dự án.

### Bước 2: Cài đặt thư viện

Mở Terminal hoặc Command Prompt tại thư mục dự án:

```bash
python -m pip install streamlit matplotlib
```

`datetime` thuộc thư viện chuẩn của Python nên không cần cài thêm.

### Bước 3: Khởi chạy

```bash
python -m streamlit run app.py
```

Mở địa chỉ được hiển thị trong Terminal (thông thường là <http://localhost:8501>). Để dừng ứng dụng, nhấn `Ctrl+C` trong Terminal.

## 5. Cấu trúc thư mục đề xuất

```text
so-tay-chi-tieu-nhom/
├── app.py       # Mã nguồn ứng dụng Streamlit
└── README.md    # Tài liệu giới thiệu và hướng dẫn sử dụng
```

## 6. Hướng dẫn sử dụng

1. **Đăng ký:** Tạo tên đăng nhập từ 3–30 ký tự, gồm chữ cái, chữ số hoặc dấu cách; nhập mật khẩu tối thiểu 6 ký tự và xác nhận lại.
2. **Đăng nhập:** Sử dụng tài khoản vừa tạo.
3. **Thiết lập nhóm:** Chọn tháng theo dõi, thêm thành viên và điều chỉnh hạn mức trong thanh bên.
4. **Nhập chi:** Chọn người chi, danh mục, nhập nội dung và số tiền lớn hơn 0, sau đó nhấn **Lưu vào sổ**.
5. **Lịch sử & Sửa/Xóa:** Chọn giao dịch cần thay đổi, cập nhật thông tin hoặc xóa giao dịch.
6. **Báo cáo:** Xem tổng chi, mức sử dụng ngân sách và các biểu đồ.
7. **Chia tiền nhóm:** Nhập tên khoản mua chung, tổng hóa đơn, người ứng tiền và thành viên không tham gia (nếu có). Xem kết quả và nhấn **Lưu kết quả chia tiền này**.

## 7. Dữ liệu mặc định

Thành viên ban đầu: Huy và Nam.

| Danh mục | Hạn mức mặc định (VNĐ) |
| --- | ---: |
| 🍔 Ăn uống | 1.500.000 |
| 🛵 Đi lại | 300.000 |
| 📚 Học tập | 500.000 |
| **Tổng** | **2.300.000** |

Các hạn mức có thể thay đổi trong thanh bên. Tài khoản, giao dịch và lịch sử ban đầu đều trống.

## 8. Nguyên lý hoạt động

### Theo dõi ngân sách

- Tổng chi tháng = tổng số tiền của các giao dịch thuộc tháng được chọn.
- Số tiền còn lại = hạn mức − số tiền đã chi.
- Tỷ lệ sử dụng = số tiền đã chi / hạn mức × 100% (với hạn mức lớn hơn 0).

| Tỷ lệ sử dụng hạn mức dương | Trạng thái |
| --- | --- |
| Dưới 80% | An toàn |
| Từ 80% đến dưới 100% | Cảnh báo |
| Từ 100% trở lên | Chạm hoặc vượt hạn mức |

Ứng dụng còn gợi ý mức chi trung bình mỗi ngày dựa trên ngân sách còn lại và số ngày còn lại ước tính.

### Chia tiền nhóm

```text
Số tiền mỗi người = Tổng hóa đơn / Số thành viên tham gia
```

Ví dụ: Huy ứng trước 300.000 đồng cho khoản ăn uống chung của Huy, Nam và Tuấn. Mỗi người chịu 100.000 đồng. Nam và Tuấn mỗi người hoàn trả Huy 100.000 đồng.

Kết quả chia tiền được lưu riêng, không tự động cộng vào tổng chi tháng.

## 9. Tổ chức mã nguồn và dữ liệu

| Thành phần | Vai trò |
| --- | --- |
| `tao_avatar()` | Tạo avatar chữ cái và màu đại diện. |
| `tai_khoan` | Lưu thông tin tài khoản trong phiên. |
| `nguoi_dung_hien_tai` | Xác định tài khoản đang đăng nhập. |
| `thanh_vien` | Danh sách thành viên nhóm. |
| `han_muc` | Từ điển danh mục và hạn mức. |
| `giao_dich` | Danh sách khoản chi. |
| `nhat_ky` | Nhật ký thêm, sửa, xóa giao dịch. |
| `lich_su_chia_tien` | Danh sách kết quả chia tiền. |
| `hieu_ung_luu` | Điều khiển thông báo sau khi lưu. |

## 10. Hạn chế của phiên bản hiện tại

- Dữ liệu chỉ lưu trong `st.session_state`, không có cơ sở dữ liệu lâu dài; có thể mất khi tải lại trang, kết thúc phiên hoặc khởi động lại ứng dụng.
- Mật khẩu lưu dưới dạng văn bản thuần trong phiên, chưa được băm; không nên sử dụng mật khẩu thật hoặc triển khai công khai như một hệ thống hoàn chỉnh.
- Chưa hỗ trợ đồng bộ nhiều người dùng, phân quyền hay nhóm dữ liệu riêng theo tài khoản.
- Bộ lọc chỉ theo tháng, chưa phân biệt năm; hạn mức dùng chung giữa các tháng.
- Gợi ý chi theo ngày giả định tháng có 30 ngày và dựa vào ngày hiện tại, chưa tính đúng theo tháng được chọn.
- Chưa kiểm tra trường hợp người ứng tiền bị loại khỏi danh sách tham gia; cần chọn người ứng tiền thuộc nhóm tham gia để kết quả phù hợp với cách chia hiện tại.
- Số tiền chia có thể bị làm tròn khi hiển thị và bị cắt phần thập phân khi lưu; chưa xử lý phần dư.
- Chưa có chức năng xuất báo cáo, xác nhận đã thanh toán hoặc sao lưu dữ liệu.

## 11. Hướng phát triển

- Tích hợp SQLite hoặc cơ sở dữ liệu phù hợp để lưu dữ liệu lâu dài.
- Băm mật khẩu, tăng cường xác thực và phân quyền.
- Hỗ trợ nhiều nhóm, đồng bộ thành viên và lọc theo tháng/năm.
- Tính số ngày thực tế của tháng và xử lý chính xác phần dư khi chia tiền.
- Bổ sung xuất Excel/CSV, theo dõi công nợ và xác nhận thanh toán.
- Kiểm thử các trường hợp nhập liệu và cải thiện an toàn khi hiển thị HTML từ dữ liệu người dùng.

---

*Tài liệu được xây dựng dựa trên mã nguồn `pythonnn.txt`. Các hướng phát triển là đề xuất, chưa được triển khai trong mã nguồn. Chưa xác định thông tin tác giả hoặc giấy phép dự án.*
