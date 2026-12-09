# 📒 Sổ Tay Chi Tiêu Cá Nhân Sinh Viên

![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-%3E%3D1.30.0-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Matplotlib](https://img.shields.io/badge/Matplotlib-%3E%3D3.7.0-11557C?style=for-the-badge)
![Storage](https://img.shields.io/badge/Storage-Local%20JSON-0D9488?style=for-the-badge)

Ứng dụng web quản lý tài chính cá nhân dành cho sinh viên, viết bằng **Python** và **Streamlit** với giao diện **Pastel** tươi sáng, trực quan. Ứng dụng hỗ trợ đa tài khoản bảo mật cục bộ, ghi chép chi tiêu theo tuần/tháng/năm, kiểm soát hạn mức ngân sách theo số ngày thực tế, trực quan hóa dữ liệu bằng biểu đồ và tính toán chia tiền nhóm có liên kết trực tiếp vào sổ cá nhân.

---

## 1. 🎯 Mục tiêu dự án

- Hỗ trợ sinh viên ghi chép và phân loại chi tiêu cá nhân rõ ràng theo **Năm / Tháng / Tuần**.
- Kiểm soát ngân sách theo từng danh mục, cảnh báo sớm khi sắp chạm hoặc vượt hạn mức và gợi ý mức chi tối đa mỗi ngày dựa trên lịch thực tế.
- Trực quan hóa thói quen chi tiêu bằng biểu đồ Donut và biểu đồ Cột so sánh đa chiều (theo danh mục, 4 tuần, 12 tháng).
- Hỗ trợ chia đều hóa đơn mua chung với bạn bè và tự động đồng bộ phần tiền của bản thân vào sổ chi tiêu cá nhân.
- Đảm bảo lưu trữ dữ liệu lâu dài, an toàn cục bộ và có cơ chế tự động sao lưu/chuyển đổi định dạng dữ liệu.

---

## 2. ✨ Điểm nâng cấp & Chức năng chính

| Nhóm chức năng | Chi tiết triển khai trong mã nguồn |
| :--- | :--- |
| **🔐 Tài khoản & Bảo mật** | Hỗ trợ đa người dùng tách biệt dữ liệu. Mật khẩu được băm bằng **PBKDF2-HMAC-SHA256** (100.000 vòng lặp, salt ngẫu nhiên 16 byte từ `secrets`), so sánh an toàn bằng `hmac.compare_digest` và chống XSS bằng `html.escape()`. |
| **💾 Lưu trữ JSON, Backup & Migration** | Lưu trữ lâu dài tại `du_lieu_so_tay.json`. Tự động sao lưu sang `du_lieu_so_tay.backup.json` nếu tệp lỗi cú pháp; tự động chuyển đổi (migration) cấu trúc dữ liệu từ phiên bản cũ và chuẩn hóa trường `id`, `nam`, `thang`, `tuan`. |
| **🎯 Quản lý Hạn mức & Danh mục** | 5 danh mục mặc định được bảo vệ; cho phép chỉnh hạn mức trực tiếp ở thanh bên, thêm danh mục tùy chỉnh và xóa danh mục tự tạo có bước xác nhận. |
| **✍️ Nhập chi nhanh** | Ghi khoản chi theo Năm (từ 2 năm trước đến 1 năm tới), Tháng và Tuần (1–4) bằng `st.form` tự động làm sạch ô nhập sau khi lưu. |
| **📖 Lịch sử & Lọc đa điều kiện** | Tìm kiếm theo từ khóa kết hợp **lọc đồng thời theo Danh mục và Tuần**; hỗ trợ sửa/xóa giao dịch theo mã `id` riêng biệt kèm **Nhật ký thay đổi (Audit Log)**. |
| **📊 Báo cáo & Tính ngày thực tế** | Chuyển đổi báo cáo **Theo Tháng / Theo Tuần**; dùng `calendar.monthrange` tính đúng số ngày thực tế của từng tháng (phân biệt tháng quá khứ, hiện tại, tương lai) để gợi ý mức chi mỗi ngày. |
| **📈 Biểu đồ & So sánh** | Biểu đồ **Donut** tỷ trọng danh mục; biểu đồ **Cột ghép** (Đã chi vs Hạn mức); biểu đồ so sánh **12 tháng** (có nút **Mở Tháng X** chuyển nhanh) và **4 tuần**, trục tiền tự động rút gọn (`k` / `tr`). |
| **🤝 Chia tiền nhóm & Tự ghi sổ** | Quản lý danh sách bạn đi cùng (tự đồng bộ khi xóa thành viên), loại trừ người không tham gia, tùy chọn **tự động ghi phần tiền của mình vào sổ cá nhân** và vẽ biểu đồ tổng tiền từng người đã ứng trả. |

---

## 3. 🛠️ Công nghệ sử dụng

| Thành phần | Công nghệ / Thư viện | Vai trò |
| :--- | :--- | :--- |
| **Ngôn ngữ** | Python 3.9+ | Ngôn ngữ lập trình chính |
| **Giao diện Web** | `streamlit >= 1.30.0` | Xây dựng UI tương tác, quản lý phiên (`st.session_state`), `st.container(border=True)`, `st.toast` và CSS Pastel |
| **Trực quan hóa** | `matplotlib >= 3.7.0` | Vẽ biểu đồ Donut, biểu đồ cột đơn và biểu đồ cột ghép |
| **Bảo mật** | `hashlib`, `hmac`, `secrets`, `html` | Băm mật khẩu PBKDF2, sinh salt/ID giao dịch ngẫu nhiên, thoát ký tự HTML chống XSS |
| **Xử lý dữ liệu & Lịch** | `json`, `os`, `re`, `calendar`, `datetime` | Lưu trữ/backup JSON, lọc emoji khi vẽ biểu đồ, tính số ngày thực tế trong tháng |

---

## 4. 🚀 Cài đặt và chạy ứng dụng

### Yêu cầu
Máy tính đã cài **Python 3.9+**, `pip` và trình duyệt web. Ứng dụng yêu cầu `streamlit >= 1.30.0` và `matplotlib >= 3.7.0`.

### Bước 1: Tải mã nguồn về máy
```bash
git clone https://github.com/<ten-tai-khoan-cua-ban>/<ten-repository>.git
cd <ten-repository>
```
*(Khuyến nghị đổi tên tệp `Pythonfinal (1).py` thành `app.py` để tránh khoảng trắng khi chạy lệnh).*

### Bước 2: Tạo và kích hoạt môi trường ảo (khuyến nghị)
```bash
# Tạo môi trường ảo
python -m venv venv

# Kích hoạt trên Windows
venv\Scripts\activate

# Kích hoạt trên macOS / Linux
source venv/bin/activate
```

### Bước 3: Cài đặt thư viện phụ thuộc
```bash
python -m pip install -r requirements.txt
```
*(Hoặc cài đặt trực tiếp: `python -m pip install "streamlit>=1.30.0" "matplotlib>=3.7.0"`)*

### Bước 4: Khởi chạy ứng dụng
```bash
python -m streamlit run app.py
```
Mở địa chỉ hiển thị trong Terminal (mặc định là `http://localhost:8501`). Nhấn `Ctrl + C` trong Terminal để dừng ứng dụng.

---

## 5. 📂 Cấu trúc thư mục đề xuất

```text
so-tay-chi-tieu-sinh-vien/
├── app.py                   # Mã nguồn chính (đổi tên từ Pythonfinal (1).py)
├── requirements.txt         # Khai báo streamlit>=1.30.0 và matplotlib>=3.7.0
├── .gitignore               # Loại trừ venv/, __pycache__/ và tệp dữ liệu JSON
├── assets/                  # (Tùy chọn) Ảnh chụp màn hình demo
├── du_lieu_so_tay.json      # Tự động sinh ra khi chạy ứng dụng (không đẩy lên GitHub)
└── README.md                # Tài liệu dự án
```

---

## 6. 🧭 Hướng dẫn sử dụng nhanh

1. **Đăng ký & Đăng nhập:** Vào tab **📝 Đăng ký tài khoản**, tạo tên đăng nhập (3–30 ký tự gồm chữ, số, dấu cách) và mật khẩu tối thiểu 6 ký tự, sau đó đăng nhập.
2. **Thiết lập thời gian & Hạn mức:** Ở thanh bên trái, chọn **Năm / Tháng**, điều chỉnh hạn mức cho từng danh mục hoặc mở mục `➕ Thêm danh mục mới`.
3. **Nhập chi cá nhân:** Vào tab **✍️ Nhập chi**, chọn Tuần, Danh mục, nhập nội dung và số tiền lớn hơn `0` rồi bấm **💾 Lưu vào sổ tay**.
4. **Tra cứu & Chỉnh sửa:** Vào tab **📖 Lịch sử & Sửa/Xóa** để tìm theo từ khóa, lọc theo danh mục/tuần, chỉnh sửa/xóa giao dịch và theo dõi **Nhật ký thay đổi**.
5. **Xem báo cáo:** Vào tab **📊 Báo cáo cá nhân** để xem thống kê Theo Tháng / Theo Tuần, biểu đồ, gợi ý mức chi mỗi ngày và so sánh 12 tháng / 4 tuần.
6. **Chia tiền nhóm:** Vào tab **🤝 Chia tiền nhóm**, thêm bạn đi cùng, nhập hóa đơn, loại trừ người không tham gia (nếu có), tích chọn **Tự động ghi phần tiền của tôi** rồi bấm **📌 Lưu kết quả chia tiền**.

---

## 7. 📋 Dữ liệu mặc định & Cấu trúc tệp JSON

Khi tạo tài khoản mới, giao dịch, nhật ký và danh sách bạn chia tiền đều trống; hệ thống khởi tạo sẵn **5 danh mục mặc định** sau:

| Danh mục | Hạn mức mặc định (VNĐ) | Ghi chú |
| :--- | ---: | :--- |
| 🍔 Ăn uống | 1.500.000 | Danh mục gốc (không cho xóa) |
| 🛵 Đi lại | 300.000 | Danh mục gốc (không cho xóa) |
| 📚 Học tập | 500.000 | Danh mục gốc (không cho xóa) |
| 🎮 Giải trí | 400.000 | Danh mục gốc (không cho xóa) |
| 🏠 Nhà trọ | 900.000 | Danh mục gốc (không cho xóa) |
| **Tổng hạn mức tháng** | **3.600.000** | Có thể thay đổi linh hoạt ở thanh bên |

**Cấu trúc tệp lưu trữ `du_lieu_so_tay.json`:**
```json
{
  "ten_dang_nhap_viet_thuong": {
    "ten_goc": "Tên hiển thị",
    "salt": "<chuỗi_hex_16_byte>",
    "mat_khau_hash": "<mã_băm_pbkdf2_sha256>",
    "du_lieu": {
      "han_muc": { "🍔 Ăn uống": 1500000 },
      "giao_dich": [
        {
          "id": "a1b2c3d4",
          "nam": 2026,
          "thang": "Tháng 12",
          "tuan": "Tuần 2",
          "khoan": "Cơm trưa",
          "danh_muc": "🍔 Ăn uống",
          "tien": 35000,
          "thoi_gian": "12:15 · 10/12/2026"
        }
      ],
      "nhat_ky": [],
      "ban_chia_tien": [],
      "lich_su_chia_tien": []
    }
  }
}
```

---

## 8. 📐 Nguyên lý hoạt động

### Theo dõi ngân sách & Gợi ý chi mỗi ngày
- Số tiền còn lại của danh mục: $\text{Còn lại} = \text{Hạn mức} - \text{Đã chi}$
- Tỷ lệ sử dụng hạn mức (khi $\text{Hạn mức} > 0$): $\text{Tỷ lệ} = \frac{\text{Đã chi}}{\text{Hạn mức}} \times 100\%$
- Số ngày thực tế trong tháng được xác định bằng `calendar.monthrange(nam, thang)[1]`:
  - **Tháng hiện tại:** $\text{Số ngày còn lại} = \max(1,\; \text{Tổng ngày trong tháng} - \text{Ngày hiện tại} + 1)$
  - **Tháng tương lai:** Tính kế hoạch trên toàn bộ số ngày của tháng đó.
  - **Tháng quá khứ:** Chốt trạng thái *Kỳ đã kết thúc* (Dư hoặc Vượt).
- Mức chi gợi ý mỗi ngày: $\text{Gợi ý/ngày} = \text{round}\left(\frac{\max(0,\; \text{Còn lại})}{\text{Số ngày còn lại}}\right)$

| Tỷ lệ sử dụng hạn mức | Trạng thái hiển thị |
| :--- | :--- |
| Dưới $80\%$ | ✅ An toàn — hiển thị mức chi gợi ý mỗi ngày |
| Từ $80\%$ đến dưới $100\%$ | ⚠️ Cảnh báo $>80\%$ — nhắc mức chi tối đa mỗi ngày |
| Từ $100\%$ trở lên | 🚨 Vượt hạn mức (`0 đ/ngày`) |

### Chia tiền nhóm & Tự động ghi sổ
$$\text{Tiền mỗi người} = \text{round}\left(\frac{\text{Tổng hóa đơn}}{\text{Số thành viên tham gia}}\right)$$

*Ví dụ:* Nhóm gồm **Bạn**, **Nam** và **Linh** đi ăn lẩu hết `300.000 đ`, **Nam** ứng tiền trả trước. Mỗi người chịu `100.000 đ` (**Bạn** và **Linh** mỗi người trả cho **Nam** `100.000 đ`). Nếu bật tùy chọn tự động ghi sổ, hệ thống sẽ thêm ngay khoản `Ăn lẩu (chia nhóm) - 100.000 đ` vào sổ chi tiêu cá nhân và ghi nhận vào Nhật ký.

---

## 9. 🧩 Kiến trúc mã nguồn (`app.py`)

Mã nguồn được tổ chức theo 6 khối logic rõ ràng trong một tệp chính:

- **Mục 0:** Cấu hình CSS Pastel, hằng số màu/danh mục/tuần, hàm bảo mật (`bam_mat_khau`, `kiem_tra_mat_khau`, `esc`), đọc/ghi/backup/migration JSON (`tai_du_lieu`, `luu_du_lieu`, `chuan_hoa_du_lieu_nd`) và hàm vẽ biểu đồ (`ve_bieu_do_donut`, `ve_bieu_do_cot`).
- **Mục 1 & 2:** Khởi tạo `st.session_state`, hiệu ứng thông báo (`st.toast`) và màn hình Đăng nhập / Đăng ký.
- **Mục 3:** Thanh bên (Sidebar) quản lý phiên đăng nhập, chọn Năm/Tháng và thêm/sửa/xóa hạn mức danh mục.
- **Mục 4:** Tổng hợp số liệu tháng, đánh giá trạng thái kỷ luật chi tiêu và hiển thị 3 thẻ KPI.
- **Mục 5:** 4 tab chức năng chính (`✍️ Nhập chi`, `📖 Lịch sử & Sửa/Xóa`, `📊 Báo cáo cá nhân`, `🤝 Chia tiền nhóm`).

---

## 10. ⚠️ Lưu ý kỹ thuật & Giới hạn hiện tại

- **Quy ước chia tuần cố định:** Mỗi tháng chia thành 4 tuần (`Ngày 1–7`, `Ngày 8–14`, `Ngày 15–21`, `Ngày 22–cuối tháng`), không chia theo lịch Thứ Hai–Chủ Nhật.
- **Lưu trữ JSON cục bộ:** Phù hợp sử dụng cá nhân trên máy (`localhost`). Chưa hỗ trợ nhiều người ghi đồng thời (concurrency) và dữ liệu sẽ đặt lại khi khởi động lại máy chủ nếu triển khai lên Streamlit Community Cloud mà không gắn cơ sở dữ liệu ngoài.
- **Tài khoản:** Chưa có tính năng đổi mật khẩu hoặc khôi phục mật khẩu khi quên.
- **Chia tiền nhóm:** Hiện áp dụng chia đều và làm tròn bằng `round()` (chưa tách phần dư lẻ vài đồng); chưa có nút sửa/xóa bản ghi trong lịch sử chia tiền.

---

## 11. 📸 Ảnh chụp màn hình

> *(Chụp ảnh màn hình thực tế từ ứng dụng, lưu vào thư mục `assets/` và cập nhật đường dẫn bên dưới)*

```markdown
![Màn hình đăng nhập](assets/dang-nhap.png)
![Màn hình báo cáo cá nhân](assets/bao-cao.png)
![Màn hình chia tiền nhóm](assets/chia-tien.png)
```

---

## 12. 🔮 Hướng phát triển

- Xuất báo cáo chi tiêu ra tệp **CSV / Excel** hoặc **PDF**.
- Nâng cấp lưu trữ từ JSON cục bộ lên cơ sở dữ liệu quan hệ (**SQLite / PostgreSQL**).
- Bổ sung quản lý **thu nhập / học bổng**, tính số dư ròng và theo dõi công nợ đã thanh toán trong chia tiền nhóm.
- Thêm chức năng đổi mật khẩu, chế độ giao diện tối (**Dark Mode**) và triển khai trực tuyến.

---

## 👤 Tác giả & 📄 Giấy phép

- **Họ và tên:** `<Điền họ tên của bạn>`
- **Lớp / Trường:** `<Điền thông tin lớp / trường>`
- **Môn học:** `<Điền tên học phần nếu là đồ án môn học>`
- **Giấy phép:** Dự án được phát hành cho mục đích học tập và sử dụng cá nhân theo giấy phép **MIT License**.