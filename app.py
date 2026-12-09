import calendar
import hashlib
import hmac
import html
import json
import os
import re
import secrets
from datetime import datetime

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import streamlit as st

st.set_page_config(page_title="Sổ Tay Chi Tiêu Cá Nhân", page_icon="📒", layout="wide")


# =====================================================================
# MỤC 0: GIAO DIỆN PASTEL TƯƠI SÁNG, HẰNG SỐ & HÀM TIỆN ÍCH
# =====================================================================
FILE_DU_LIEU = "du_lieu_so_tay.json"
BANG_MAU = ["#FB8C5B", "#38BDF8", "#34D399", "#A78BFA", "#FBBF24", "#F472B6", "#2DD4BF"]
DANH_MUC_MAC_DINH = {
    "🍔 Ăn uống": 1500000,
    "🛵 Đi lại": 300000,
    "📚 Học tập": 500000,
    "🎮 Giải trí": 400000,
    "🏠 Nhà trọ": 900000,
}
DANH_SACH_THANG = [f"Tháng {i}" for i in range(1, 13)]
DANH_SACH_TUAN = ["Tuần 1", "Tuần 2", "Tuần 3", "Tuần 4"]
MO_TA_TUAN = {
    "Tuần 1": "Ngày 1–7",
    "Tuần 2": "Ngày 8–14",
    "Tuần 3": "Ngày 15–21",
    "Tuần 4": "Ngày 22–cuối tháng",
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


def esc(chuoi):
    return html.escape(str(chuoi))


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
    # Tương thích tài khoản tạo từ bản Pastel cũ (dùng salt.encode("utf-8"))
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

    # Chuyển đổi danh sách thành viên nếu đến từ bản cũ có key "thanh_vien"
    if "thanh_vien" in dl and not dl["ban_chia_tien"]:
        dl["ban_chia_tien"] = [
            tv for tv in dl["thanh_vien"] if str(tv).strip().lower() != ten_goc.strip().lower()
        ]

    # Chuẩn hóa từng giao dịch (bổ sung id, thang dạng "Tháng X", tuan, nam)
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

    # Tự động chuyển đổi nếu tệp dùng cấu trúc {"tai_khoan": ..., "du_lieu": ...} của bản trước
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


def bo_emoji(van_ban):
    sach = re.sub(r"[\U00010000-\U0010ffff\u2600-\u27bf\ufe0f]", "", str(van_ban)).strip()
    return sach if sach else str(van_ban)


def lay_tuan_hien_tai():
    return DANH_SACH_TUAN[min(3, (datetime.now().day - 1) // 7)]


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


def dinh_dang_truc_tien(gia_tri, _):
    if gia_tri >= 1_000_000:
        return f"{f'{gia_tri / 1_000_000:.1f}'.rstrip('0').rstrip('.')}tr"
    if gia_tri >= 1_000:
        return f"{f'{gia_tri / 1_000:.1f}'.rstrip('0').rstrip('.')}k"
    return f"{int(gia_tri)}"


def ve_bieu_do_donut(du_lieu_dict, tieu_de):
    with st.container(border=True):
        st.markdown(f"**{tieu_de}**")
        ds_sap_xep = sorted(
            [(muc, tien) for muc, tien in du_lieu_dict.items() if tien > 0],
            key=lambda x: x[1],
            reverse=True,
        )
        if not ds_sap_xep:
            st.caption("Chưa có dữ liệu để vẽ biểu đồ.")
            return

        tong_tien = sum(x[1] for x in ds_sap_xep)
        tien_ve = [x[1] for x in ds_sap_xep]
        mau_ve = [BANG_MAU[i % len(BANG_MAU)] for i in range(len(ds_sap_xep))]

        c_donut, c_leg = st.columns([1, 1.15])
        with c_donut:
            fig, ax = plt.subplots(figsize=(3.4, 3.4))
            fig.patch.set_facecolor("#FFFFFF")
            ax.pie(
                tien_ve,
                colors=mau_ve,
                startangle=90,
                counterclock=False,
                wedgeprops={"width": 0.40, "edgecolor": "#FFFFFF", "linewidth": 2.2},
            )
            ax.text(0, 0.12, "Tổng chi", ha="center", va="center", fontsize=9.5, color="#64748B")
            ax.text(0, -0.09, f"{tong_tien:,} đ", ha="center", va="center", fontsize=11, fontweight="bold", color="#1E2433")
            ax.axis("equal")
            fig.tight_layout(pad=0.2)
            st.pyplot(fig)
            plt.close(fig)

        with c_leg:
            st.write("")
            for i, (muc, tien) in enumerate(ds_sap_xep):
                pct = (tien / tong_tien) * 100
                st.markdown(
                    f"<div style='display:flex;justify-content:space-between;align-items:center;"
                    f"padding:6px 10px;margin-bottom:5px;background:#F8F7FC;border:1px solid #EAE6F7;"
                    f"border-radius:9px;font-size:13px;'>"
                    f"<div><span style='display:inline-block;width:10px;height:10px;border-radius:3px;"
                    f"background:{mau_ve[i]};margin-right:7px;'></span><b>{esc(muc)}</b></div>"
                    f"<div><b>{pct:.0f}%</b> &bull; {tien:,} đ</div></div>",
                    unsafe_allow_html=True,
                )


def ve_bieu_do_cot(nhan, gia_tri, mau_cot, tieu_de, figsize=(5.2, 3.5), goc_xoay=0, han_muc_ss=None):
    with st.container(border=True):
        st.markdown(f"**{tieu_de}**")
        fig, ax = plt.subplots(figsize=figsize)
        fig.patch.set_facecolor("#FFFFFF")
        ax.set_facecolor("#FFFFFF")
        vi_tri = list(range(len(nhan)))

        if han_muc_ss is not None:
            do_rong = 0.36
            ax.bar([i - do_rong / 2 for i in vi_tri], gia_tri, width=do_rong, label="Đã chi", color="#FB8C5B", edgecolor="#FFFFFF")
            ax.bar([i + do_rong / 2 for i in vi_tri], han_muc_ss, width=do_rong, label="Hạn mức", color="#CBD5E1", edgecolor="#FFFFFF")
            ax.legend(frameon=False, fontsize=9, loc="upper right")
        else:
            ax.bar(vi_tri, gia_tri, color=mau_cot, edgecolor="#FFFFFF", width=0.52)

        ax.set_xticks(vi_tri)
        ax.set_xticklabels(
            nhan,
            rotation=goc_xoay,
            ha="right" if goc_xoay else "center",
            fontsize=9,
            color="#334155",
        )
        ax.set_ylim(bottom=0)
        ax.yaxis.set_major_formatter(FuncFormatter(dinh_dang_truc_tien))
        ax.tick_params(axis="y", colors="#64748B", labelsize=9)
        ax.yaxis.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
        ax.set_axisbelow(True)
        for vien in ("top", "right"):
            ax.spines[vien].set_visible(False)
        for vien in ("left", "bottom"):
            ax.spines[vien].set_color("#E2E8F0")

        fig.tight_layout(pad=0.4)
        st.pyplot(fig)
        plt.close(fig)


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


def ghi_nhat_ky(thao_tac, chi_tiet, hien_toast=False):
    nhat_ky.append({
        "thoi_gian": datetime.now().strftime("%H:%M · %d/%m/%Y"),
        "thao_tac": thao_tac,
        "chi_tiet": chi_tiet,
    })
    luu_du_lieu(du_lieu_he_thong)
    if hien_toast:
        st.session_state.hieu_ung_luu = True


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
            ghi_nhat_ky("Xóa danh mục", f"Đã xóa danh mục hạn mức '{muc_xoa}'")
            st.toast(f"🗑️ Đã xóa {muc_xoa}!")
            st.rerun()
        if cot_huy.button("Hủy", type="secondary", use_container_width=True, key=f"huy_xoa_{tk_id}"):
            st.session_state.dm_cho_xoa = None
            st.rerun()

tong_han_muc = sum(han_muc.values())
st.sidebar.caption(f"Tổng hạn mức tháng: **{tong_han_muc:,} đ**")


# =====================================================================
# MỤC 4: TỔNG HỢP SỐ LIỆU, HEADER & 3 THẺ KPI
# =====================================================================
gd_thang_nay = [
    gd for gd in giao_dich
    if gd["thang"] == thang_chon and gd.get("nam", nam_hien_tai) == nam_chon
]
tong_chi_thang = sum(gd["tien"] for gd in gd_thang_nay)

chi_theo_muc = {muc: 0 for muc in han_muc}
chi_theo_tuan = {tuan: 0 for tuan in DANH_SACH_TUAN}
so_gd_tuan = {tuan: 0 for tuan in DANH_SACH_TUAN}

for gd in gd_thang_nay:
    dm = gd["danh_muc"]
    chi_theo_muc[dm] = chi_theo_muc.get(dm, 0) + gd["tien"]
    tuan = gd.get("tuan", "Tuần 1")
    chi_theo_tuan[tuan] = chi_theo_tuan.get(tuan, 0) + gd["tien"]
    so_gd_tuan[tuan] = so_gd_tuan.get(tuan, 0) + 1

muc_chi_nhieu_nhat, tien_lon_nhat = max(
    chi_theo_muc.items(),
    key=lambda cap: cap[1],
    default=("Chưa có", 0),
)
if tien_lon_nhat == 0:
    muc_chi_nhieu_nhat = "Chưa có"

so_muc_canh_bao = sum(
    1 for muc, hm in han_muc.items()
    if hm > 0 and chi_theo_muc.get(muc, 0) >= hm * 0.8
)
chi_12_thang = {
    thang: sum(
        gd["tien"] for gd in giao_dich
        if gd["thang"] == thang and gd.get("nam", nam_hien_tai) == nam_chon
    )
    for thang in DANH_SACH_THANG
}

if tong_chi_thang == 0:
    trang_thai, mau_nen_tt, mau_chu_tt = "🌱 Tháng mới tinh tươm — Sẵn sàng ghi chép!", "#E3FAEE", "#0F7652"
elif so_muc_canh_bao == 0:
    trang_thai, mau_nen_tt, mau_chu_tt = "🌿 Chi tiêu rất kỷ luật — Tiếp tục phát huy!", "#E3FAEE", "#0F7652"
elif so_muc_canh_bao == 1:
    trang_thai, mau_nen_tt, mau_chu_tt = "🍂 Nhắc nhẹ: 1 danh mục sắp chạm hạn mức!", "#FEF7DB", "#A16207"
else:
    trang_thai, mau_nen_tt, mau_chu_tt = "🔥 Cảnh báo: Nhiều danh mục sắp/vượt mức!", "#FFF1F2", "#BE123C"

st.markdown(f"""
<div class='pastel-header'>
  <div style='display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;'>
    <div>
      <h2 style='margin:0;color:#1E2433;'>📒 Sổ Tay Chi Tiêu Cá Nhân — {esc(thang_chon)}/{nam_chon}</h2>
      <p style='margin:4px 0 0;color:#4B5568;font-size:14px;'>
        👤 <b>{nguoi_dung_safe}</b> &bull; 🧾 <b>{len(gd_thang_nay)} giao dịch</b> trong tháng
      </p>
    </div>
    <div style='background:{mau_nen_tt};color:{mau_chu_tt};padding:7px 13px;border-radius:12px;
                font-size:13.5px;font-weight:600;border:1px solid rgba(0,0,0,0.06);'>
      {trang_thai}
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

cot_kpi1, cot_kpi2, cot_kpi3 = st.columns(3)
with cot_kpi1:
    with st.container(border=True):
        st.metric("💰 Tổng chi cá nhân", f"{tong_chi_thang:,} đ")
with cot_kpi2:
    with st.container(border=True):
        st.metric("📌 Chi nhiều nhất", muc_chi_nhieu_nhat, f"{tien_lon_nhat:,} đ")
with cot_kpi3:
    with st.container(border=True):
        st.metric("⚠️ Danh mục sắp/vượt mức", f"{so_muc_canh_bao} danh mục")
st.write("")


# =====================================================================
# MỤC 5: 4 TAB CHỨC NĂNG CHÍNH
# =====================================================================
tab_nhap, tab_lich_su, tab_bao_cao, tab_chia_tien = st.tabs([
    "✍️ Nhập chi",
    "📖 Lịch sử & Sửa/Xóa",
    "📊 Báo cáo cá nhân",
    "🤝 Chia tiền nhóm",
])


# ---------------------------------------------------------------------
# TAB 1: NHẬP KHOẢN CHI CÁ NHÂN (BỌC ST.FORM TỰ XÓA Ô SAU KHI LƯU)
# ---------------------------------------------------------------------
with tab_nhap:
    with st.container(border=True):
        st.subheader(f"✍️ Ghi khoản chi cá nhân ({thang_chon}/{nam_chon})")

        with st.form(f"form_nhap_chi_{tk_id}", clear_on_submit=True):
            cot_trai, cot_phai = st.columns(2)
            with cot_trai:
                tuan_nhap = st.selectbox(
                    "Tuần chi tiêu:",
                    DANH_SACH_TUAN,
                    index=DANH_SACH_TUAN.index(lay_tuan_hien_tai()),
                    format_func=lambda t: f"{t} ({MO_TA_TUAN[t]})",
                )
                danh_muc_chon = st.selectbox("Danh mục phân loại:", list(han_muc.keys()))
            with cot_phai:
                khoan_chi = st.text_input("Nội dung chi:", placeholder="Ví dụ: Cơm trưa, Đổ xăng, In tài liệu...")
                so_tien = st.number_input("Số tiền (VNĐ):", min_value=0, step=1000)

            st.caption("💡 Thêm hoặc xóa danh mục tùy chỉnh ở mục **Hạn mức cá nhân** bên thanh trái.")
            submitted_chi = st.form_submit_button("💾 Lưu vào sổ tay")

        if submitted_chi:
            if not danh_muc_chon or not khoan_chi.strip() or so_tien <= 0:
                st.warning("Vui lòng nhập đầy đủ nội dung, danh mục và số tiền lớn hơn 0.")
            else:
                giao_dich.append({
                    "id": secrets.token_hex(4),
                    "nam": nam_chon,
                    "thang": thang_chon,
                    "tuan": tuan_nhap,
                    "khoan": khoan_chi.strip(),
                    "danh_muc": danh_muc_chon,
                    "tien": int(so_tien),
                    "thoi_gian": datetime.now().strftime("%H:%M · %d/%m/%Y"),
                })
                ghi_nhat_ky(
                    "Thêm mới",
                    f"[{thang_chon}/{nam_chon} · {tuan_nhap}] Chi {int(so_tien):,} đ cho '{khoan_chi.strip()}' ({danh_muc_chon})",
                    hien_toast=True,
                )
                st.rerun()


# ---------------------------------------------------------------------
# TAB 2: LỊCH SỬ (TÌM KIẾM + LỌC DANH MỤC/TUẦN), SỬA/XÓA & NHẬT KÝ
# ---------------------------------------------------------------------
with tab_lich_su:
    vi_tri_thang = [
        i for i, gd in enumerate(giao_dich)
        if gd["thang"] == thang_chon and gd.get("nam", nam_hien_tai) == nam_chon
    ]

    if not vi_tri_thang:
        with st.container(border=True):
            st.markdown(
                f"<div style='text-align:center;padding:18px;'><div style='font-size:36px;'>📭</div>"
                f"<h4 style='margin:6px 0;'>Trang sổ {esc(thang_chon)}/{nam_chon} đang trống</h4>"
                f"<p style='margin:0;color:#64748B;'>Chuyển sang tab <b>✍️ Nhập chi</b> để ghi khoản đầu tiên nhé!</p></div>",
                unsafe_allow_html=True,
            )
    else:
        with st.container(border=True):
            st.subheader(f"📖 Các khoản đã ghi ({thang_chon}/{nam_chon})")

            ds_dm_trong_thang = []
            for idx in vi_tri_thang:
                dm_item = giao_dich[idx]["danh_muc"]
                if dm_item not in ds_dm_trong_thang:
                    ds_dm_trong_thang.append(dm_item)

            f1, f2, f3 = st.columns([1.6, 1, 1])
            tu_khoa = f1.text_input(
                "🔍 Tìm nhanh theo nội dung:",
                placeholder="Gõ từ khóa (VD: Cơm, Xăng, Sách...)",
                key=f"tim_ls_{tk_id}_{nam_chon}_{thang_chon}",
            )
            loc_dm = f2.selectbox(
                "🗂️ Lọc theo danh mục:",
                ["Tất cả danh mục"] + ds_dm_trong_thang,
                key=f"loc_dm_{tk_id}_{nam_chon}_{thang_chon}",
            )
            loc_tuan = f3.selectbox(
                "📅 Lọc theo tuần:",
                ["Tất cả các tuần"] + DANH_SACH_TUAN,
                key=f"loc_tuan_{tk_id}_{nam_chon}_{thang_chon}",
            )

            q = tu_khoa.strip().lower()
            vi_tri_loc = [
                idx for idx in vi_tri_thang
                if (loc_tuan == "Tất cả các tuần" or giao_dich[idx].get("tuan", "Tuần 1") == loc_tuan)
                and (loc_dm == "Tất cả danh mục" or giao_dich[idx]["danh_muc"] == loc_dm)
                and (
                    q == ""
                    or q in giao_dich[idx]["khoan"].lower()
                    or q in giao_dich[idx]["danh_muc"].lower()
                )
            ]
            tong_loc = sum(giao_dich[idx]["tien"] for idx in vi_tri_loc)
            st.caption(f"Hiển thị **{len(vi_tri_loc)}/{len(vi_tri_thang)}** giao dịch &bull; Tổng đang xem: **{tong_loc:,} đ**")

            if not vi_tri_loc:
                st.info("Không tìm thấy giao dịch nào khớp với bộ lọc hiện tại.")
            else:
                for stt, idx in enumerate(vi_tri_loc, start=1):
                    gd = giao_dich[idx]
                    bg_dm, txt_dm = mau_danh_muc(gd["danh_muc"])
                    st.markdown(
                        f"<div style='display:flex;justify-content:space-between;align-items:center;"
                        f"padding:8px 10px;border-bottom:1px solid #EEF0F7;'>"
                        f"<div><b>#{stt}</b> &middot; <b>{esc(gd['khoan'])}</b> "
                        f"<span style='background:{bg_dm};color:{txt_dm};padding:2px 9px;border-radius:8px;"
                        f"font-size:12.5px;font-weight:600;'>{esc(gd['danh_muc'])}</span> "
                        f"<span style='color:#64748B;font-size:12px;'>&middot; {esc(gd.get('tuan', 'Tuần 1'))}</span></div>"
                        f"<div style='text-align:right;'><b style='color:#C2410C;'>{gd['tien']:,} đ</b><br>"
                        f"<span style='font-size:12px;color:#64748B;'>{esc(gd['thoi_gian'])}</span></div></div>",
                        unsafe_allow_html=True,
                    )

            st.write("")
            with st.expander("✏️ Sửa hoặc Xóa giao dịch nhập sai"):
                ds_sua_idx = vi_tri_loc if vi_tri_loc else vi_tri_thang
                nhan_gd = [
                    f"#{stt} - [{giao_dich[idx].get('tuan', 'Tuần 1')}] {giao_dich[idx]['khoan']} ({giao_dich[idx]['tien']:,} đ)"
                    for stt, idx in enumerate(ds_sua_idx, start=1)
                ]
                chon_sua = st.selectbox("Chọn giao dịch muốn sửa / xóa:", nhan_gd, key=f"sel_sua_{tk_id}")
                idx_that = ds_sua_idx[nhan_gd.index(chon_sua)]
                gd_cu = giao_dich[idx_that]
                gd_id = gd_cu["id"]

                cot_s1, cot_s2 = st.columns(2)
                tuan_cu = gd_cu.get("tuan", "Tuần 1")
                sua_tuan = cot_s1.selectbox(
                    "Sửa tuần:",
                    DANH_SACH_TUAN,
                    index=DANH_SACH_TUAN.index(tuan_cu) if tuan_cu in DANH_SACH_TUAN else 0,
                    key=f"sua_tuan_{tk_id}_{gd_id}",
                )
                ds_dm_sua = list(han_muc.keys())
                if gd_cu["danh_muc"] not in ds_dm_sua:
                    ds_dm_sua.append(gd_cu["danh_muc"])
                sua_dm = cot_s1.selectbox(
                    "Sửa danh mục:",
                    ds_dm_sua,
                    index=ds_dm_sua.index(gd_cu["danh_muc"]),
                    key=f"sua_dm_{tk_id}_{gd_id}",
                )
                sua_khoan = cot_s2.text_input("Sửa nội dung chi:", value=gd_cu["khoan"], key=f"sua_khoan_{tk_id}_{gd_id}")
                sua_tien = cot_s2.number_input(
                    "Sửa số tiền (VNĐ):",
                    min_value=1,
                    value=max(1, int(gd_cu["tien"])),
                    step=1000,
                    key=f"sua_tien_{tk_id}_{gd_id}",
                )

                b_luu, b_xoa, _ = st.columns([1, 1, 1.5])
                if b_luu.button("✅ Cập nhật", type="primary", use_container_width=True, key=f"btn_upd_{tk_id}"):
                    if not sua_khoan.strip():
                        st.warning("Nội dung chi không được để trống.")
                    else:
                        giao_dich[idx_that] = {
                            "id": gd_id,
                            "nam": gd_cu.get("nam", nam_chon),
                            "thang": thang_chon,
                            "tuan": sua_tuan,
                            "khoan": sua_khoan.strip(),
                            "danh_muc": sua_dm,
                            "tien": int(sua_tien),
                            "thoi_gian": gd_cu["thoi_gian"],
                        }
                        ghi_nhat_ky(
                            "Chỉnh sửa",
                            f"Sửa '{gd_cu['khoan']}' ({gd_cu['tien']:,} đ) ➡️ '{sua_khoan.strip()}' ({int(sua_tien):,} đ, {sua_tuan})",
                            hien_toast=True,
                        )
                        st.rerun()

                if b_xoa.button("🗑️ Xóa khoản này", type="secondary", use_container_width=True, key=f"btn_del_{tk_id}"):
                    gd_bi_xoa = giao_dich.pop(idx_that)
                    ghi_nhat_ky("Xóa", f"Đã xóa '{gd_bi_xoa['khoan']}' ({gd_bi_xoa['tien']:,} đ)", hien_toast=True)
                    st.rerun()

    st.write("")
    with st.expander("🕒 Nhật ký thêm & chỉnh sửa (Lịch sử thay đổi)", expanded=True):
        if not nhat_ky:
            st.caption("Chưa có lịch sử thay đổi nào.")
        else:
            for log in reversed(nhat_ky):
                st.markdown(
                    f"<div style='font-size:13.5px;margin-bottom:4px;'>&bull; "
                    f"<b>[{esc(log['thoi_gian'])}]</b> — <b>{esc(log['thao_tac'])}</b>: {esc(log['chi_tiet'])}</div>",
                    unsafe_allow_html=True,
                )


# ---------------------------------------------------------------------
# TAB 3: BÁO CÁO CÁ NHÂN (THÁNG / TUẦN + SO SÁNH 12 THÁNG & 4 TUẦN)
# ---------------------------------------------------------------------
with tab_bao_cao:
    che_do_bc = st.radio(
        "Xem báo cáo chi tiết theo:",
        ["🗓️ Theo Tháng", "📅 Theo Tuần"],
        horizontal=True,
        key="che_do_bao_cao",
    )

    if che_do_bc == "🗓️ Theo Tháng":
        with st.container(border=True):
            tb_moi_lan = tong_chi_thang / len(gd_thang_nay) if gd_thang_nay else 0
            ty_le_hm = (tong_chi_thang / tong_han_muc * 100) if tong_han_muc else 0
            st.subheader(f"👤 Báo cáo tháng của {nguoi_dung} ({thang_chon}/{nam_chon})")
            r1, r2, r3 = st.columns(3)
            r1.metric("Tỷ lệ dùng hạn mức", f"{ty_le_hm:.0f}%")
            r2.metric("Trung bình / lần chi", f"{tb_moi_lan:,.0f} đ")
            r3.metric("Ngân sách còn lại", f"{tong_han_muc - tong_chi_thang:,} đ")

        if tong_chi_thang > 0:
            bd1, bd2 = st.columns([1.15, 1])
            with bd1:
                ve_bieu_do_donut(chi_theo_muc, f"🍩 Tỷ lệ chi tiêu theo danh mục ({thang_chon})")
            with bd2:
                ds_dm_bd = list(han_muc.keys()) + [
                    muc for muc, tien in chi_theo_muc.items() if muc not in han_muc and tien > 0
                ]
                ve_bieu_do_cot(
                    [bo_emoji(muc) for muc in ds_dm_bd],
                    [chi_theo_muc.get(muc, 0) for muc in ds_dm_bd],
                    None,
                    f"📊 So sánh Đã chi vs Hạn mức ({thang_chon})",
                    goc_xoay=18 if len(ds_dm_bd) > 4 else 0,
                    han_muc_ss=[han_muc.get(muc, 0) for muc in ds_dm_bd],
                )
        else:
            with st.container(border=True):
                st.info(f"Chưa có giao dịch nào trong {thang_chon}/{nam_chon} để vẽ biểu đồ.")

        st.subheader(f"🎯 Tình hình hạn mức & gợi ý chi mỗi ngày ({thang_chon}/{nam_chon})")
        so_thang = DANH_SACH_THANG.index(thang_chon) + 1
        so_ngay_thang = calendar.monthrange(nam_chon, so_thang)[1]
        ky_chon = (nam_chon, so_thang)
        ky_hien_tai = (hom_nay.year, hom_nay.month)
        if ky_chon < ky_hien_tai:
            trang_thai_ky, ngay_con_lai = "qua_khu", 0
        elif ky_chon == ky_hien_tai:
            trang_thai_ky, ngay_con_lai = "hien_tai", max(1, so_ngay_thang - hom_nay.day + 1)
        else:
            trang_thai_ky, ngay_con_lai = "tuong_lai", so_ngay_thang

        ds_hm_items = list(han_muc.items())
        for start in range(0, len(ds_hm_items), 3):
            cols_hm = st.columns(3)
            for j in range(3):
                if start + j < len(ds_hm_items):
                    muc, hm = ds_hm_items[start + j]
                    with cols_hm[j]:
                        with st.container(border=True):
                            da_chi = chi_theo_muc.get(muc, 0)
                            con_lai = hm - da_chi
                            st.markdown(f"**{muc}**")
                            st.caption(f"Đã chi **{da_chi:,} đ** / {hm:,} đ")
                            st.progress(min(da_chi / hm, 1.0) if hm > 0 else 0.0)

                            if trang_thai_ky == "qua_khu":
                                if hm > 0 and da_chi > hm:
                                    st.error(f"🚨 Kỳ đã kết thúc • Vượt {da_chi - hm:,} đ")
                                else:
                                    st.info(f"📅 Kỳ đã kết thúc • Dư {max(0, con_lai):,} đ")
                            else:
                                nhan_ngay = f"Còn {ngay_con_lai} ngày" if trang_thai_ky == "hien_tai" else f"Kế hoạch {so_ngay_thang} ngày"
                                if hm > 0 and da_chi >= hm:
                                    st.error("🚨 Vượt hạn mức! (0 đ/ngày)")
                                elif hm > 0 and da_chi >= hm * 0.8:
                                    st.warning(f"⚠️ >80% • {nhan_ngay} • Tối đa **{round(con_lai / ngay_con_lai):,} đ/ngày**")
                                else:
                                    st.info(f"✅ {nhan_ngay} • **{round(max(0, con_lai) / ngay_con_lai):,} đ/ngày**")
    else:
        tuan_bc = st.selectbox(
            "Chọn tuần muốn xem:",
            DANH_SACH_TUAN,
            index=DANH_SACH_TUAN.index(lay_tuan_hien_tai()),
            format_func=lambda t: f"{t} ({MO_TA_TUAN[t]})",
            key="tuan_bc_chon",
        )
        gd_tuan_bc = [gd for gd in gd_thang_nay if gd.get("tuan", "Tuần 1") == tuan_bc]
        tong_tuan_bc = sum(gd["tien"] for gd in gd_tuan_bc)
        chi_muc_tuan = {}
        for gd in gd_tuan_bc:
            chi_muc_tuan[gd["danh_muc"]] = chi_muc_tuan.get(gd["danh_muc"], 0) + gd["tien"]

        with st.container(border=True):
            tb_gd_tuan = (tong_tuan_bc / len(gd_tuan_bc)) if gd_tuan_bc else 0
            ty_trong = (tong_tuan_bc / tong_chi_thang * 100) if tong_chi_thang else 0
            st.subheader(f"📅 Báo cáo {tuan_bc} ({MO_TA_TUAN[tuan_bc]}) — {thang_chon}/{nam_chon}")
            w1, w2, w3 = st.columns(3)
            w1.metric(f"Tổng chi {tuan_bc}", f"{tong_tuan_bc:,} đ", f"{len(gd_tuan_bc)} giao dịch")
            w2.metric("Trung bình / lần chi", f"{tb_gd_tuan:,.0f} đ")
            w3.metric("Tỷ trọng tháng", f"{ty_trong:.0f}%")

        if tong_tuan_bc > 0:
            t1, t2 = st.columns([1.15, 1])
            with t1:
                ve_bieu_do_donut(chi_muc_tuan, f"🍩 Tỷ lệ theo danh mục ({tuan_bc})")
            with t2:
                nhan_tuan = [bo_emoji(muc) for muc in chi_muc_tuan]
                mau_tuan = [BANG_MAU[i % len(BANG_MAU)] for i in range(len(nhan_tuan))]
                ve_bieu_do_cot(
                    nhan_tuan,
                    list(chi_muc_tuan.values()),
                    mau_tuan,
                    f"📊 Chi tiêu từng danh mục ({tuan_bc})",
                    goc_xoay=18 if len(nhan_tuan) > 4 else 0,
                )
        else:
            with st.container(border=True):
                st.info(f"Chưa có giao dịch nào trong {tuan_bc}.")

    st.divider()
    st.subheader("⚖️ So sánh giữa các tháng và các tuần")
    tab_ss_thang, tab_ss_tuan = st.tabs(["🗓️ So sánh 12 tháng", "📅 So sánh 4 tuần"])

    with tab_ss_thang:
        mau_12 = ["#0D9488" if thang == thang_chon else "#A78BFA" for thang in DANH_SACH_THANG]
        ve_bieu_do_cot(
            [f"T{i}" for i in range(1, 13)],
            [chi_12_thang[thang] for thang in DANH_SACH_THANG],
            mau_12,
            f"🗓️ Biểu đồ so sánh 12 tháng năm {nam_chon}",
            figsize=(9, 3.1),
        )
        grid_thang = st.columns(4)
        for i, thang in enumerate(DANH_SACH_THANG):
            with grid_thang[i % 4]:
                with st.container(border=True):
                    st.write(f"**{thang}**" + (" ✨" if thang == thang_chon else ""))
                    st.write(f"**{chi_12_thang[thang]:,} đ**")
                    kieu = "primary" if thang == thang_chon else "secondary"
                    if st.button(f"Mở {thang}", key=f"mo_{thang}", type=kieu, use_container_width=True):
                        st.session_state.thang_chon = thang
                        st.rerun()

    with tab_ss_tuan:
        grid_tuan = st.columns(4)
        for i, tuan in enumerate(DANH_SACH_TUAN):
            with grid_tuan[i]:
                with st.container(border=True):
                    ty_le_t = (chi_theo_tuan[tuan] / tong_chi_thang * 100) if tong_chi_thang else 0
                    st.markdown(
                        f"**{tuan}** &middot; <span style='color:#64748B;font-size:12px;'>{MO_TA_TUAN[tuan]}</span>",
                        unsafe_allow_html=True,
                    )
                    st.metric(f"{so_gd_tuan[tuan]} giao dịch", f"{chi_theo_tuan[tuan]:,} đ", f"{ty_le_t:.0f}% tháng")

        ve_bieu_do_cot(
            DANH_SACH_TUAN,
            [chi_theo_tuan[tuan] for tuan in DANH_SACH_TUAN],
            BANG_MAU[:4],
            f"📊 So sánh 4 tuần trong {thang_chon}/{nam_chon}",
            figsize=(9, 3.1),
        )
        loc_tuan_ss = st.selectbox("Xem nhanh giao dịch của:", ["Tất cả 4 tuần"] + DANH_SACH_TUAN, key="ss_loc_tuan")
        ds_gd_t = [
            gd for gd in gd_thang_nay
            if loc_tuan_ss == "Tất cả 4 tuần" or gd.get("tuan", "Tuần 1") == loc_tuan_ss
        ]
        with st.container(border=True):
            if not ds_gd_t:
                st.info("Chưa có khoản chi nào trong khoảng thời gian này.")
            else:
                for gd in ds_gd_t:
                    st.markdown(
                        f"<div style='font-size:13.5px;padding:4px 0;border-bottom:1px solid #EEF0F7;'>&bull; "
                        f"<b>{esc(gd.get('tuan', 'Tuần 1'))}</b> | {esc(gd['danh_muc'])} — "
                        f"<b>{esc(gd['khoan'])}</b>: <b style='color:#C2410C;'>{gd['tien']:,} đ</b> "
                        f"<span style='color:#64748B;font-size:12px;'>({esc(gd['thoi_gian'])})</span></div>",
                        unsafe_allow_html=True,
                    )


# ---------------------------------------------------------------------
# TAB 4: CHIA TIỀN NHÓM (+ TỰ GHI SỔ CÁ NHÂN & BIỂU ĐỒ ỨNG TIỀN)
# ---------------------------------------------------------------------
with tab_chia_tien:
    ds_chia_tien = [nguoi_dung] + ban_chia_tien

    # Xóa trắng ô nhập chia tiền sau khi lưu thành công
    if st.session_state.reset_ct:
        st.session_state[f"ct_ten_{tk_id}"] = ""
        st.session_state[f"ct_tong_{tk_id}"] = 0
        st.session_state[f"ct_loai_{tk_id}"] = []
        st.session_state.reset_ct = False

    # Đồng bộ lựa chọn nếu vừa xóa thành viên đang được chọn
    if f"ct_loai_{tk_id}" in st.session_state:
        st.session_state[f"ct_loai_{tk_id}"] = [
            tv for tv in st.session_state[f"ct_loai_{tk_id}"] if tv in ds_chia_tien
        ]
    if f"ct_tra_{tk_id}" in st.session_state and st.session_state[f"ct_tra_{tk_id}"] not in ds_chia_tien:
        st.session_state[f"ct_tra_{tk_id}"] = nguoi_dung

    c_nhom1, c_nhom2 = st.columns([1, 1.45])

    with c_nhom1:
        with st.container(border=True):
            st.markdown("**👥 Thành viên chia tiền**")
            with st.form(f"form_tv_{tk_id}", clear_on_submit=True):
                ten_ban_moi = st.text_input(
                    "Tên bạn đi cùng:",
                    label_visibility="collapsed",
                    placeholder="Nhập tên bạn đi cùng (VD: Nam, Linh)...",
                )
                submitted_ban = st.form_submit_button("➕ Thêm người", use_container_width=True)

            if submitted_ban:
                ten_ban_sach = ten_ban_moi.strip()
                if not ten_ban_sach:
                    st.warning("Vui lòng nhập tên người muốn thêm.")
                elif any(tv.lower() == ten_ban_sach.lower() for tv in ds_chia_tien):
                    st.warning("Tên này đã có trong danh sách.")
                else:
                    ban_chia_tien.append(ten_ban_sach)
                    luu_du_lieu(du_lieu_he_thong)
                    st.toast(f"Đã thêm {ten_ban_sach}!", icon="👥")
                    st.rerun()

            html_tv = "".join(
                f"<span class='person-chip'>{tao_avatar(tv)}{esc(tv)}"
                f"{' (Bạn)' if tv == nguoi_dung else ''}</span>"
                for tv in ds_chia_tien
            )
            st.markdown(html_tv, unsafe_allow_html=True)

            if ban_chia_tien:
                st.write("")
                with st.expander("🗑️ Xóa người nhập sai"):
                    nguoi_xoa = st.selectbox("Chọn người cần xóa:", ban_chia_tien, key=f"sel_del_ban_{tk_id}")
                    if st.button("Xóa người này", type="secondary", use_container_width=True, key=f"btn_del_ban_{tk_id}"):
                        ban_chia_tien.remove(nguoi_xoa)
                        ghi_nhat_ky("Xóa thành viên", f"Đã xóa '{nguoi_xoa}' khỏi danh sách chia tiền")
                        st.toast(f"🗑️ Đã xóa {nguoi_xoa}!")
                        st.rerun()
            else:
                st.caption("Chủ sổ luôn được giữ lại. Thêm bạn đi cùng để chia tiền nhé.")

    with c_nhom2:
        with st.container(border=True):
            st.markdown("**🤝 Tính toán chia đều khoản mua chung**")

            r1, r2 = st.columns(2)
            ten_khoan_chung = r1.text_input("Tên khoản chung:", placeholder="VD: Ăn lẩu, Trà sữa nhóm...", key=f"ct_ten_{tk_id}")
            nguoi_tra = r1.selectbox("Người đã ứng tiền trả trước:", ds_chia_tien, key=f"ct_tra_{tk_id}")
            tong_tien_chung = r2.number_input("Tổng hóa đơn (VNĐ):", min_value=0, step=1000, key=f"ct_tong_{tk_id}")
            khong_tham_gia = r2.multiselect("Loại trừ người KHÔNG tham gia:", ds_chia_tien, key=f"ct_loai_{tk_id}")

            tham_gia = [tv for tv in ds_chia_tien if tv not in khong_tham_gia]

            if not tham_gia:
                st.error("Phải có ít nhất 1 người tham gia.")
            elif tong_tien_chung > 0:
                tien_moi_nguoi = round(tong_tien_chung / len(tham_gia))
                st.info(f"👥 **{len(tham_gia)} người** tham gia ➡️ Mỗi người: **{tien_moi_nguoi:,} đ**")

                for tv in tham_gia:
                    if tv != nguoi_tra:
                        st.markdown(
                            f"<div style='margin:5px 0;font-size:14px;'>{tao_avatar(tv)}<b>{esc(tv)}</b> trả cho "
                            f"{tao_avatar(nguoi_tra)}<b>{esc(nguoi_tra)}</b>: "
                            f"<b style='color:#C2410C;'>{tien_moi_nguoi:,} đ</b></div>",
                            unsafe_allow_html=True,
                        )

                tu_dong_ghi_so = False
                dm_ghi_so = list(han_muc.keys())[0] if han_muc else "🍔 Ăn uống"
                tuan_ghi_so = lay_tuan_hien_tai()
                if nguoi_dung in tham_gia and han_muc:
                    tu_dong_ghi_so = st.checkbox(
                        f"Tự động ghi phần tiền của tôi ({tien_moi_nguoi:,} đ) vào sổ {thang_chon}/{nam_chon}",
                        value=True,
                        key=f"ct_auto_{tk_id}",
                    )
                    if tu_dong_ghi_so:
                        c_dm_ct, c_tuan_ct = st.columns(2)
                        ds_dm_chia = list(han_muc.keys())
                        idx_md = ds_dm_chia.index("🍔 Ăn uống") if "🍔 Ăn uống" in ds_dm_chia else 0
                        dm_ghi_so = c_dm_ct.selectbox("Danh mục ghi vào sổ:", ds_dm_chia, index=idx_md, key=f"ct_dm_{tk_id}")
                        tuan_ghi_so = c_tuan_ct.selectbox(
                            "Tuần ghi vào sổ:",
                            DANH_SACH_TUAN,
                            index=DANH_SACH_TUAN.index(lay_tuan_hien_tai()),
                            key=f"ct_tuan_{tk_id}",
                        )

                if st.button("📌 Lưu kết quả chia tiền", type="primary", key=f"btn_luu_ct_{tk_id}"):
                    if not ten_khoan_chung.strip():
                        st.warning("Vui lòng nhập tên khoản mua chung.")
                    else:
                        lich_su_chia_tien.append({
                            "khoan": ten_khoan_chung.strip(),
                            "tong": int(tong_tien_chung),
                            "nguoi_tra": nguoi_tra,
                            "tham_gia": ", ".join(tham_gia),
                            "moi_nguoi": tien_moi_nguoi,
                        })
                        if tu_dong_ghi_so and tien_moi_nguoi > 0:
                            giao_dich.append({
                                "id": secrets.token_hex(4),
                                "nam": nam_chon,
                                "thang": thang_chon,
                                "tuan": tuan_ghi_so,
                                "khoan": f"{ten_khoan_chung.strip()} (chia nhóm)",
                                "danh_muc": dm_ghi_so,
                                "tien": tien_moi_nguoi,
                                "thoi_gian": datetime.now().strftime("%H:%M · %d/%m/%Y"),
                            })
                            ghi_nhat_ky(
                                "Chia tiền & Ghi sổ",
                                f"[{thang_chon}/{nam_chon} · {tuan_ghi_so}] Ghi phần chia '{ten_khoan_chung.strip()}' ({tien_moi_nguoi:,} đ, {dm_ghi_so})",
                                hien_toast=True,
                            )
                        else:
                            luu_du_lieu(du_lieu_he_thong)
                            st.session_state.hieu_ung_luu = True
                        st.session_state.reset_ct = True
                        st.rerun()

    if lich_su_chia_tien:
        st.write("")
        g_col1, g_col2 = st.columns([1.05, 1.25])
        with g_col1:
            da_ung = {tv: 0 for tv in ds_chia_tien}
            for item in lich_su_chia_tien:
                nt = item["nguoi_tra"]
                da_ung[nt] = da_ung.get(nt, 0) + item["tong"]
            ds_ung = sorted(da_ung.items(), key=lambda x: x[1], reverse=True)
            ve_bieu_do_cot(
                [x[0] for x in ds_ung],
                [x[1] for x in ds_ung],
                [BANG_MAU[i % len(BANG_MAU)] for i in range(len(ds_ung))],
                "📊 Tổng tiền từng người đã ứng trả",
            )
        with g_col2:
            with st.container(border=True):
                st.markdown("**📑 Lịch sử các khoản đã chia**")
                for item in reversed(lich_su_chia_tien):
                    st.markdown(
                        f"<div style='font-size:13.5px;padding:6px 0;border-bottom:1px solid #EEF0F7;'>&bull; "
                        f"<b>{esc(item['khoan'])}</b> ({item['tong']:,} đ — <b>{esc(item['nguoi_tra'])}</b> trả) | "
                        f"Tham gia: <i>{esc(item['tham_gia'])}</i> ➡️ <b style='color:#C2410C;'>{item['moi_nguoi']:,} đ/người</b></div>",
                        unsafe_allow_html=True,
                    )
