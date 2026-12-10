import streamlit as st

def tinh_toan_chi_tieu(danh_sach_giao_dich):
    tien_an_uong = 0
    tien_di_lai = 0
    tien_hoc_tap = 0
    chi_theo_nguoi = {}

    for item in danh_sach_giao_dich:
        # 1. Tính tổng theo từng danh mục
        if item["danh_muc"] == "Ăn uống":
            tien_an_uong += item["tien"]
        elif item["danh_muc"] == "Đi lại":
            tien_di_lai += item["tien"]
        elif item["danh_muc"] == "Học tập":
            tien_hoc_tap += item["tien"]

        # 2. Tính tổng tiền chi của từng người
        ten_nguoi = item["nguoi"]
        if ten_nguoi in chi_theo_nguoi:
            chi_theo_nguoi[ten_nguoi] += item["tien"]
        else:
            chi_theo_nguoi[ten_nguoi] = item["tien"]

    return tien_an_uong, tien_di_lai, tien_hoc_tap, chi_theo_nguoi

def kiem_tra_han_muc(ten_muc, da_tieu, han_muc):
    st.write(f"**{ten_muc}:** Đã chi {da_tieu:,} đ / Hạn mức {han_muc:,} đ")
    if da_tieu >= han_muc:
        st.error(f"🚨 Nguy hiểm: Danh mục {ten_muc} đã VƯỢT HẠN MỨC!")
    elif da_tieu >= han_muc * 0.8:
        st.warning(f"⚠️ Chú ý: Danh mục {ten_muc} đã tiêu hơn 80% hạn mức!")
    else:
        st.info(f"An toàn: Danh mục {ten_muc} vẫn trong kế hoạch.")