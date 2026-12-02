import streamlit as st
import matplotlib.pyplot as plt

def ve_bao_cao_truc_quan(tien_an_uong, tien_di_lai, tien_hoc_tap, chi_theo_nguoi):
    tong_toan_bo = tien_an_uong + tien_di_lai + tien_hoc_tap

    if tong_toan_bo > 0:
        # 1. Biểu đồ hình tròn: Phân bổ theo danh mục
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

        # 2. Biểu đồ hình cột: Chi tiêu của từng người
        st.write("#### Biểu đồ hình cột: Chi tiêu của từng người trong nhóm")
        danh_sach_nguoi = list(chi_theo_nguoi.keys())
        danh_sach_tien = list(chi_theo_nguoi.values())

        fig2, ax2 = plt.subplots()
        ax2.bar(danh_sach_nguoi, danh_sach_tien, color="green")
        ax2.set_ylabel("VNĐ")
        st.pyplot(fig2)
    else:
        st.write("Chưa có giao dịch nào được ghi lại để vẽ biểu đồ.")