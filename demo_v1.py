import streamlit as st
import matplotlib.pyplot as plt

st.title("Sổ Chi Tiêu Nhóm Sinh Viên")

# 1. TẠO DỮ LIỆU BAN ĐẦU
if "giao_dich" not in st.session_state:
    st.session_state.giao_dich = []

# Đặt mục tiêu hạn mức cố định cho từng mục
han_muc_an_uong = 1500000
han_muc_di_lai = 300000
han_muc_hoc_tap = 500000

# -------------------------------------------------------------
# PHẦN 1: NHẬP KHOẢN CHI MỚI (CHI TIÊU NHÓM & PHÂN LOẠI)
# -------------------------------------------------------------
st.subheader("1. Nhập khoản chi mới")

nguoi_chi = st.text_input("Tên người chi (ví dụ: Huy, Nam):")
khoan_chi = st.text_input("Nội dung chi (ví dụ: Ăn trưa, Đổ xăng):")
danh_muc = st.selectbox("Chọn danh mục:", ["Ăn uống", "Đi lại", "Học tập"])
so_tien = st.number_input("Số tiền (VNĐ):", min_value=0, step=1000)

if st.button("Lưu khoản chi"):
    if nguoi_chi != "" and khoan_chi != "" and so_tien > 0:
        # Gom thông tin vào một từ điển và đưa vào danh sách
        item_moi = {
            "nguoi": nguoi_chi,
            "khoan": khoan_chi,
            "danh_muc": danh_muc,
            "tien": int(so_tien)
        }
        st.session_state.giao_dich.append(item_moi)
        st.success("Đã lưu thành công!")
        st.rerun()
    else:
        st.warning("Vui lòng điền đủ thông tin và số tiền lớn hơn 0.")

# -------------------------------------------------------------
# PHẦN 2: TÍNH TOÁN TIỀN ĐÃ TIÊU (DÙNG VÒNG LẶP FOR CƠ BẢN)
# -------------------------------------------------------------
tien_an_uong = 0
tien_di_lai = 0
tien_hoc_tap = 0
chi_theo_nguoi = {}

for item in st.session_state.giao_dich:
    # 1. Tính tổng theo từng danh mục
    if item["danh_muc"] == "Ăn uống":
        tien_an_uong = tien_an_uong + item["tien"]
    elif item["danh_muc"] == "Đi lại":
        tien_di_lai = tien_di_lai + item["tien"]
    elif item["danh_muc"] == "Học tập":
        tien_hoc_tap = tien_hoc_tap + item["tien"]
        
    # 2. Tính tổng tiền chi của từng người
    ten_nguoi = item["nguoi"]
    if ten_nguoi in chi_theo_nguoi:
        chi_theo_nguoi[ten_nguoi] = chi_theo_nguoi[ten_nguoi] + item["tien"]
    else:
        chi_theo_nguoi[ten_nguoi] = item["tien"]

# -------------------------------------------------------------
# PHẦN 3: CẢNH BÁO NHẮC NHỞ KHI GẦN / VƯỢT HẠN MỨC
# -------------------------------------------------------------
st.write("---")
st.subheader("2. Tình hình hạn mức chi tiêu")

def kiem_tra_han_muc(ten_muc, da_tieu, han_muc):
    st.write(f"**{ten_muc}:** Đã chi {da_tieu:,} đ / Hạn mức {han_muc:,} đ")
    if da_tieu >= han_muc:
        st.error(f"🚨 Nguy hiểm: Danh mục {ten_muc} đã VƯỢT HẠN MỨC!")
    elif da_tieu >= han_muc * 0.8:
        st.warning(f"⚠️ Chú ý: Danh mục {ten_muc} đã tiêu hơn 80% hạn mức!")
    else:
        st.info(f"An toàn: Danh mục {ten_muc} vẫn trong kế hoạch.")

kiem_tra_han_muc("Ăn uống", tien_an_uong, han_muc_an_uong)
kiem_tra_han_muc("Đi lại", tien_di_lai, han_muc_di_lai)
kiem_tra_han_muc("Học tập", tien_hoc_tap, han_muc_hoc_tap)

# -------------------------------------------------------------
# PHẦN 4: VẼ BIỂU ĐỒ BÁO CÁO (TRÒN + CỘT)
# -------------------------------------------------------------
st.write("---")
st.subheader("3. Báo cáo thống kê trực quan")

tong_toan_bo = tien_an_uong + tien_di_lai + tien_hoc_tap

if tong_toan_bo > 0:
    # 1. Biểu đồ hình tròn: Chỉ đưa danh mục có số tiền > 0 vào vẽ để không đè chữ
    st.write("#### Biểu đồ hình tròn: Phân bổ theo danh mục")
    nhan_ve = []
    tien_ve = []

    if tien_an_uong > 0:
        nhan_ve.append("Ăn uống")
        tien_ve.append(tien_an_uong)

    if tien_di_lai > 0:
        nhan_ve.append("Đi lại")
        tien_ve.append(tien_di_lai)

    if tien_hoc_tap > 0:
        nhan_ve.append("Học tập")
        tien_ve.append(tien_hoc_tap)

    fig1, ax1 = plt.subplots()
    ax1.pie(tien_ve, labels=nhan_ve, autopct="%1.1f%%")
    st.pyplot(fig1)

    # 2. Biểu đồ hình cột: So sánh số tiền chi giữa các thành viên trong nhóm
    st.write("#### Biểu đồ hình cột: Chi tiêu của từng người trong nhóm")
    danh_sach_nguoi = list(chi_theo_nguoi.keys())
    danh_sach_tien = list(chi_theo_nguoi.values())
    
    fig2, ax2 = plt.subplots()
    ax2.bar(danh_sach_nguoi, danh_sach_tien, color="green")
    ax2.set_ylabel("VNĐ")
    st.pyplot(fig2)
else:
    st.write("Chưa có giao dịch nào được ghi lại để vẽ biểu đồ.")