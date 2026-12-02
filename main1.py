import streamlit as st
from xu_ly import tinh_toan_chi_tieu, kiem_tra_han_muc
from bieu_do import ve_bao_cao_truc_quan

st.title("Sổ Chi Tiêu Nhóm Sinh Viên")

# 1. TẠO DỮ LIỆU BAN ĐẦU
if "giao_dich" not in st.session_state:
    st.session_state.giao_dich = []

han_muc_an_uong = 1500000
han_muc_di_lai = 300000
han_muc_hoc_tap = 500000

# PHẦN 1: NHẬP KHOẢN CHI MỚI
st.subheader("1. Nhập khoản chi mới")
nguoi_chi = st.text_input("Tên người chi (ví dụ: Huy, Nam):")
khoan_chi = st.text_input("Nội dung chi (ví dụ: Ăn trưa, Đổ xăng):")
danh_muc = st.selectbox("Chọn danh mục:", ["Ăn uống", "Đi lại", "Học tập"])
so_tien = st.number_input("Số tiền (VNĐ):", min_value=0, step=1000)

if st.button("Lưu khoản chi"):
    if nguoi_chi != "" and khoan_chi != "" and so_tien > 0:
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

# PHẦN 2 & 3: TÍNH TOÁN & CẢNH BÁO HẠN MỨC
tien_an_uong, tien_di_lai, tien_hoc_tap, chi_theo_nguoi = tinh_toan_chi_tieu(st.session_state.giao_dich)

st.write("---")
st.subheader("2. Tình hình hạn mức chi tiêu")
kiem_tra_han_muc("Ăn uống", tien_an_uong, han_muc_an_uong)
kiem_tra_han_muc("Đi lại", tien_di_lai, han_muc_di_lai)
kiem_tra_han_muc("Học tập", tien_hoc_tap, han_muc_hoc_tap)

# PHẦN 4: VẼ BIỂU ĐỒ BÁO CÁO
st.write("---")
st.subheader("3. Báo cáo thống kê trực quan")
ve_bao_cao_truc_quan(tien_an_uong, tien_di_lai, tien_hoc_tap, chi_theo_nguoi)