import hashlib
import hmac
import json
import os
import secrets
from datetime import datetime

import streamlit as st

from bieu_do import (
    DANH_SACH_THANG,
    esc,
    hien_thi_header_va_kpi,
    hien_thi_tab_bao_cao,
    tong_hop_so_lieu,
)
from xu_ly import (
    ghi_nhat_ky,
    hien_thi_tab_chia_tien,
    hien_thi_tab_lich_su,
    hien_thi_tab_nhap_chi,
)

st.set_page_config(page_title="Sổ Tay Chi Tiêu Cá Nhân", page_icon="📒", layout="wide")


# =====================================================================
# MỤC 0: GIAO DIỆN PASTEL, HẰNG SỐ & HÀM HỆ THỐNG / BẢO MẬT
# =====================================================================
FILE_DU_LIEU = "du_lieu_so_tay.json"
DANH_MUC_MAC_DINH = {
    "🍔 Ăn uống": 1500000,
    "🛵 Đi lại": 300000,
    "📚 Học tập": 500000,
    "🎮 Giải trí": 400000,
    "🏠 Nhà trọ": 900000,
}
QUY_TAC_MAU_DM = [
    ("ăn", "#FFF0E6", "#B44618"),
    ("đi", "#E6F6FE", "#0369A1"),
    ("học", "#E3FAEE", "#0F7652"),
    ("giải", "#F3EBFF", "#6D28D9"),
    ("nhà", "#FEF7DB", "#A16207"),
    ("trọ", "#FEF7DB", "#A16207"),
]

st.markdown("""
<style>
.stApp {
    background-color: #F8F7FC;
    background-image:
        radial-gradient(circle at 10% 6%, rgba(167, 243, 208, 0.30), transparent 34%),
        radial-gradient(circle at 90% 10%, rgba(254, 215, 170, 0.30), transparent 34%),
        radial-gradient(#DDD8EE 1px, transparent 1px);
    background-size: 100% 100%, 100% 100%, 24px 24px;
}
.block-container {
    padding-top: 1.4rem !important;
    padding-bottom: 2.2rem !important;
    max-width: 1220px;
}
section[data-testid="stSidebar"] {
    background-color: #FCFBFF;
    border-right: 1px solid #EAE6F7;
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF !important;
    border: 1px solid #EAE6F7 !important;
    border-radius: 16px !important;
    box-shadow: 0 4px 16px rgba(15, 23, 42, 0.04) !important;
    padding: 12px 14px !important;
}
.stButton > button[kind="primary"],
.stFormSubmitButton > button {
    background: linear-gradient(135deg, #0D9488, #0F766E) !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 11px !important;
    font-weight: 600 !important;
}
.stButton > button[kind="primary"]:hover,
.stFormSubmitButton > button:hover {
    filter: brightness(0.95);
}
.stButton > button[kind="secondary"] {
    background-color: #F8FAFC !important;
    color: #334155 !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 11px !important;
    font-weight: 600 !important;
}
.stButton > button[kind="secondary"]:hover {
    background-color: #F1F5F9 !important;
    border-color: #94A3B8 !important;
}
.pastel-header {
    background: linear-gradient(125deg, #DCFCE7 0%, #FFEDD5 52%, #EDE9FE 100%);
    border: 1px solid #E6E1F6;
    border-radius: 18px;
    padding: 18px 22px;
    margin-bottom: 14px;
}
.person-chip {
    display: inline-flex;
    align-items: center;
    background: #F8F7FC;
    border: 1px solid #E6E1F6;
    border-radius: 16px;
    padding: 4px 12px 4px 6px;
    margin: 3px 6px 3px 0;
    font-size: 13.5px;
    font-weight: 600;
    color: #1E2433;
}
</style>
""", unsafe_allow_html=True)


def tao_du_lieu_mac_dinh():
    return {
        "han_muc": dict(DANH_MUC_MAC_DINH),
        "giao_dich": [],
        "nhat_ky": [],
        "ban_chia_tien": [],
        "lich_su_chia_tien": [],
    }


def bam_mat_khau(mat_khau, salt_hex=None):
    if salt_hex is None:
        salt_hex = secrets.token_hex(16)
    ma_bam = hashlib.pbkdf2_hmac(
        "sha256",
        mat_khau.encode("utf-8"),
        bytes.fromhex(salt_hex),
        100_000,
    ).hex()
    return salt_hex, ma_bam


def kiem_tra_mat_khau(tai_khoan, mat_khau):
    if not isinstance(tai_khoan, dict):
        return False
    salt_hex = tai_khoan.get("salt")
    hash_luu = tai_khoan.get("mat_khau_hash")
    if not salt_hex or not hash_luu:
        return False
    try:
        _, ma_bam_hex = bam_mat_khau(mat_khau, salt_hex)
        if hmac.compare_digest(ma_bam_hex, hash_luu):
            return True
    except ValueError:
        pass
    ma_bam_utf8 = hashlib.pbkdf2_hmac(
        "sha256",
        mat_khau.encode("utf-8"),
        salt_hex.encode("utf-8"),
        100_000,
    ).hex()
    return hmac.compare_digest(ma_bam_utf8, hash_luu)


def luu_du_lieu(du_lieu):
    try:
        with open(FILE_DU_LIEU, "w", encoding="utf-8") as f:
            json.dump(du_lieu, f, ensure_ascii=False, indent=2)
    except OSError:
        st.error("Không thể ghi tệp dữ liệu cục bộ. Vui lòng kiểm tra quyền thư mục.")


def chuan_hoa_du_lieu_nd(dl_tho, ten_goc):
    dl = dict(dl_tho) if isinstance(dl_tho, dict) else {}
    mac_dinh = tao_du_lieu_mac_dinh()
    for khoa, gia_tri in mac_dinh.items():
        if khoa not in dl:
            dl[khoa] = gia_tri

    if "thanh_vien" in dl and not dl["ban_chia_tien"]:
        dl["ban_chia_tien"] = [
            tv for tv in dl["thanh_vien"] if str(tv).strip().lower() != ten_goc.strip().lower()
        ]

    nam_mac_dinh = datetime.now().year
    for gd in dl["giao_dich"]:
        gd.setdefault("id", secrets.token_hex(4))
        gd.setdefault("nam", nam_mac_dinh)
        gd.setdefault("tuan", "Tuần 1")
        if isinstance(gd.get("thang"), int):
            gd["thang"] = f"Tháng {gd['thang']}"
    return dl


def tai_du_lieu():
    if not os.path.exists(FILE_DU_LIEU):
        return {}
    try:
        with open(FILE_DU_LIEU, "r", encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, OSError):
        try:
            os.replace(FILE_DU_LIEU, "du_lieu_so_tay.backup.json")
        except OSError:
            pass
        st.warning("Tệp dữ liệu bị lỗi cú pháp, đã sao lưu sang `du_lieu_so_tay.backup.json` và tạo sổ mới.")
        return {}

    if not isinstance(data, dict):
        return {}

    if isinstance(data.get("tai_khoan"), dict) and isinstance(data.get("du_lieu"), dict):
        chuyen_doi = {}
        for tk_key, info in data["tai_khoan"].items():
            if isinstance(info, dict):
                ten_goc = info.get("ten_goc", tk_key)
                chuyen_doi[tk_key] = {
                    "ten_goc": ten_goc,
                    "salt": info.get("salt", ""),
                    "mat_khau_hash": info.get("mat_khau_hash", ""),
                    "du_lieu": chuan_hoa_du_lieu_nd(data["du_lieu"].get(tk_key), ten_goc),
                }
        luu_du_lieu(chuyen_doi)
        return chuyen_doi

    return data


def tao_avatar(ten):
    ten_sach = str(ten).strip()
    ky_tu = ten_sach[0].upper() if ten_sach else "?"
    bang_avt = ["#10B981", "#F97316", "#3B82F6", "#8B5CF6", "#EC4899", "#F59E0B"]
    mau = bang_avt[ord(ky_tu) % len(bang_avt)]
    return (
        f"<span style='display:inline-flex;align-items:center;justify-content:center;"
        f"width:24px;height:24px;border-radius:50%;background:{mau};color:#fff;"
        f"font-weight:700;font-size:12px;margin-right:7px;'>{esc(ky_tu)}</span>"
    )


def mau_danh_muc(ten_danh_muc):
    ten_thuong = str(ten_danh_muc).lower()
    for tu_khoa, mau_nen, mau_chu in QUY_TAC_MAU_DM:
        if tu_khoa in ten_thuong:
            return mau_nen, mau_chu
    return "#FCE8F3", "#BE185D"


# =====================================================================
# MỤC 1 & 2: KHỞI TẠO PHIÊN & MÀN HÌNH ĐĂNG NHẬP / ĐĂNG KÝ
# =====================================================================
hom_nay = datetime.now()
du_lieu_he_thong = tai_du_lieu()

trang_thai_mac_dinh = {
    "tk_id": None,
    "nguoi_dung_hien_tai": None,
    "hieu_ung_luu": False,
    "reset_ct": False,
    "thang_chon": f"Tháng {hom_nay.month}",
    "nam_chon": hom_nay.year,
    "dm_cho_xoa": None,
}
for khoa, gia_tri in trang_thai_mac_dinh.items():
    st.session_state.setdefault(khoa, gia_tri)

if st.session_state.hieu_ung_luu:
    st.toast("📒 Đã lưu vào sổ tay cá nhân!", icon="✨")
    st.session_state.hieu_ung_luu = False

if not st.session_state.nguoi_dung_hien_tai or st.session_state.tk_id not in du_lieu_he_thong:
    _, col_giua, _ = st.columns([1, 2, 1])
    with col_giua:
        st.markdown("""
        <div class='pastel-header'>
            <h2 style='margin:0;color:#1E2433;'>📒 Sổ Tay Chi Tiêu Cá Nhân Sinh Viên</h2>
            <p style='margin:6px 0 0;color:#4B5568;font-size:14.5px;'>
                Ghi chép theo tuần &amp; tháng • Giữ vững hạn mức • Hỗ trợ chia tiền nhóm
            </p>
        </div>
        """, unsafe_allow_html=True)

        tab_dn, tab_dk = st.tabs(["🔑 Đăng nhập", "📝 Đăng ký tài khoản"])

        with tab_dn:
            with st.container(border=True):
                with st.form("form_dang_nhap"):
                    dn_ten = st.text_input("Tên đăng nhập:", key="dn_ten")
                    dn_mk = st.text_input("Mật khẩu:", type="password", key="dn_mk")
                    submitted_dn = st.form_submit_button("Đăng nhập", use_container_width=True)

                if submitted_dn:
                    ten_chuan = dn_ten.strip().lower()
                    tai_khoan = du_lieu_he_thong.get(ten_chuan)
                    if tai_khoan and kiem_tra_mat_khau(tai_khoan, dn_mk):
                        tai_khoan["du_lieu"] = chuan_hoa_du_lieu_nd(tai_khoan.get("du_lieu"), tai_khoan["ten_goc"])
                        luu_du_lieu(du_lieu_he_thong)
                        st.session_state.tk_id = ten_chuan
                        st.session_state.nguoi_dung_hien_tai = tai_khoan["ten_goc"]
                        st.session_state.dm_cho_xoa = None
                        st.session_state.hieu_ung_luu = True
                        st.rerun()
                    else:
                        st.error("Sai tên đăng nhập hoặc mật khẩu.")

        with tab_dk:
            with st.container(border=True):
                with st.form("form_dang_ky", clear_on_submit=True):
                    dk_ten = st.text_input("Tên đăng nhập (3–30 ký tự, gồm chữ, số, dấu cách):", key="dk_ten")
                    dk_mk = st.text_input("Mật khẩu (tối thiểu 6 ký tự):", type="password", key="dk_mk")
                    dk_mk2 = st.text_input("Nhập lại mật khẩu:", type="password", key="dk_mk2")
                    submitted_dk = st.form_submit_button("Tạo tài khoản", use_container_width=True)

                if submitted_dk:
                    ten_sach = dk_ten.strip()
                    ten_hop_le = 3 <= len(ten_sach) <= 30 and all(ch.isalnum() or ch == " " for ch in ten_sach)
                    if not ten_hop_le:
                        st.warning("Tên đăng nhập phải từ 3–30 ký tự (chữ cái, số hoặc dấu cách).")
                    elif ten_sach.lower() in du_lieu_he_thong:
                        st.warning("Tên đăng nhập này đã tồn tại.")
                    elif len(dk_mk) < 6:
                        st.warning("Mật khẩu phải có ít nhất 6 ký tự.")
                    elif dk_mk != dk_mk2:
                        st.warning("Mật khẩu nhập lại không khớp.")
                    else:
                        salt_hex, ma_bam = bam_mat_khau(dk_mk)
                        du_lieu_he_thong[ten_sach.lower()] = {
                            "ten_goc": ten_sach,
                            "salt": salt_hex,
                            "mat_khau_hash": ma_bam,
                            "du_lieu": tao_du_lieu_mac_dinh(),
                        }
                        luu_du_lieu(du_lieu_he_thong)
                        st.balloons()
                        st.success("Đăng ký thành công! Bạn có thể chuyển sang tab Đăng nhập.")
    st.stop()


# Nạp dữ liệu riêng của tài khoản đang đăng nhập
tk_id = st.session_state.tk_id
nguoi_dung = st.session_state.nguoi_dung_hien_tai
nguoi_dung_safe = esc(nguoi_dung)

du_lieu_nd = chuan_hoa_du_lieu_nd(du_lieu_he_thong[tk_id].get("du_lieu"), nguoi_dung)
du_lieu_he_thong[tk_id]["du_lieu"] = du_lieu_nd

han_muc = du_lieu_nd["han_muc"]
giao_dich = du_lieu_nd["giao_dich"]
nhat_ky = du_lieu_nd["nhat_ky"]
ban_chia_tien = du_lieu_nd["ban_chia_tien"]
lich_su_chia_tien = du_lieu_nd["lich_su_chia_tien"]


# =====================================================================
# MỤC 3: THANH BÊN (TÀI KHOẢN, NĂM/THÁNG & QUẢN LÝ HẠN MỨC)
# =====================================================================
st.sidebar.markdown(
    f"<div style='display:flex;align-items:center;margin-bottom:8px;'>"
    f"{tao_avatar(nguoi_dung)}<span>Sổ của <b>{nguoi_dung_safe}</b></span></div>",
    unsafe_allow_html=True,
)
if st.sidebar.button("🚪 Đăng xuất", type="secondary", use_container_width=True):
    st.session_state.nguoi_dung_hien_tai = None
    st.session_state.tk_id = None
    st.session_state.dm_cho_xoa = None
    st.rerun()

st.sidebar.divider()
nam_hien_tai = hom_nay.year
ds_nam = sorted({nam_hien_tai - 2, nam_hien_tai - 1, nam_hien_tai, nam_hien_tai + 1, st.session_state.nam_chon})
cot_nam, cot_thang = st.sidebar.columns(2)
nam_chon = cot_nam.selectbox("📆 Năm:", ds_nam, index=ds_nam.index(st.session_state.nam_chon))
thang_chon = cot_thang.selectbox(
    "📅 Tháng:",
    DANH_SACH_THANG,
    index=DANH_SACH_THANG.index(st.session_state.thang_chon),
)
st.session_state.nam_chon = nam_chon
st.session_state.thang_chon = thang_chon

st.sidebar.divider()
st.sidebar.subheader("🎯 Hạn mức cá nhân trong tháng")

co_doi_hm = False
for muc in list(han_muc.keys()):
    gia_tri_moi = int(
        st.sidebar.number_input(
            f"{muc} (VNĐ):",
            min_value=0,
            value=int(han_muc[muc]),
            step=50000,
            key=f"hm_{tk_id}_{muc}",
        )
    )
    if gia_tri_moi != han_muc[muc]:
        han_muc[muc] = gia_tri_moi
        co_doi_hm = True
if co_doi_hm:
    luu_du_lieu(du_lieu_he_thong)

with st.sidebar.expander("➕ Thêm danh mục mới"):
    with st.form(f"form_add_dm_{tk_id}", clear_on_submit=True):
        ten_dm_moi = st.text_input("Tên danh mục (VD: ☕ Cà phê):")
        hm_dm_moi = st.number_input("Hạn mức tháng (VNĐ):", min_value=0, value=500000, step=50000)
        submitted_dm = st.form_submit_button("➕ Thêm vào hạn mức", use_container_width=True)

    if submitted_dm:
        ten_dm_sach = ten_dm_moi.strip()
        if not ten_dm_sach:
            st.warning("Vui lòng nhập tên danh mục.")
        elif any(muc_cu.lower() == ten_dm_sach.lower() for muc_cu in han_muc):
            st.warning("Danh mục này đã tồn tại.")
        else:
            han_muc[ten_dm_sach] = int(hm_dm_moi)
            ghi_nhat_ky(
                nhat_ky,
                du_lieu_he_thong,
                luu_du_lieu,
                "Thêm danh mục",
                f"Thêm '{ten_dm_sach}' (hạn mức {int(hm_dm_moi):,} đ/tháng)",
                hien_toast=True,
            )
            st.rerun()

muc_tuy_chinh = [muc for muc in han_muc if muc not in DANH_MUC_MAC_DINH]
if muc_tuy_chinh:
    st.sidebar.caption("Quản lý danh mục tự tạo:")
    cot_chon_xoa, cot_nut_xoa = st.sidebar.columns([2.2, 1.1])
    muc_muon_xoa = cot_chon_xoa.selectbox(
        "Chọn danh mục muốn xóa:",
        muc_tuy_chinh,
        label_visibility="collapsed",
        key=f"chon_xoa_{tk_id}",
    )
    if cot_nut_xoa.button("🗑️ Xóa", type="secondary", use_container_width=True, key=f"nut_xoa_{tk_id}"):
        st.session_state.dm_cho_xoa = muc_muon_xoa
        st.rerun()

    if st.session_state.dm_cho_xoa in han_muc:
        muc_xoa = st.session_state.dm_cho_xoa
        st.sidebar.error(f"Xác nhận xóa danh mục **{muc_xoa}**?")
        cot_xn, cot_huy = st.sidebar.columns(2)
        if cot_xn.button("🗑️ Xác nhận", type="secondary", use_container_width=True, key=f"xn_xoa_{tk_id}"):
            han_muc.pop(muc_xoa, None)
            st.session_state.pop(f"hm_{tk_id}_{muc_xoa}", None)
            st.session_state.dm_cho_xoa = None
            ghi_nhat_ky(
                nhat_ky,
                du_lieu_he_thong,
                luu_du_lieu,
                "Xóa danh mục",
                f"Đã xóa danh mục hạn mức '{muc_xoa}'",
            )
            st.toast(f"🗑️ Đã xóa {muc_xoa}!")
            st.rerun()
        if cot_huy.button("Hủy", type="secondary", use_container_width=True, key=f"huy_xoa_{tk_id}"):
            st.session_state.dm_cho_xoa = None
            st.rerun()

tong_han_muc = sum(han_muc.values())
st.sidebar.caption(f"Tổng hạn mức tháng: **{tong_han_muc:,} đ**")


# =====================================================================
# MỤC 4 & 5: TÍCH HỢP KPI VÀ 4 TAB CHỨC NĂNG CHÍNH
# =====================================================================
so_lieu = tong_hop_so_lieu(giao_dich, han_muc, thang_chon, nam_chon, nam_hien_tai)
hien_thi_header_va_kpi(nguoi_dung_safe, thang_chon, nam_chon, so_lieu)

tab_nhap, tab_lich_su, tab_bao_cao, tab_chia_tien = st.tabs([
    "✍️ Nhập chi",
    "📖 Lịch sử & Sửa/Xóa",
    "📊 Báo cáo cá nhân",
    "🤝 Chia tiền nhóm",
])

with tab_nhap:
    hien_thi_tab_nhap_chi(
        tk_id,
        thang_chon,
        nam_chon,
        han_muc,
        giao_dich,
        nhat_ky,
        du_lieu_he_thong,
        luu_du_lieu,
    )

with tab_lich_su:
    hien_thi_tab_lich_su(
        tk_id,
        thang_chon,
        nam_chon,
        nam_hien_tai,
        han_muc,
        giao_dich,
        nhat_ky,
        du_lieu_he_thong,
        luu_du_lieu,
        mau_danh_muc,
    )

with tab_bao_cao:
    hien_thi_tab_bao_cao(
        nguoi_dung,
        thang_chon,
        nam_chon,
        hom_nay,
        han_muc,
        tong_han_muc,
        so_lieu,
    )

with tab_chia_tien:
    hien_thi_tab_chia_tien(
        tk_id,
        nguoi_dung,
        thang_chon,
        nam_chon,
        han_muc,
        giao_dich,
        nhat_ky,
        ban_chia_tien,
        lich_su_chia_tien,
        du_lieu_he_thong,
        luu_du_lieu,
        tao_avatar,
    )