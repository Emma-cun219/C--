import streamlit as st
import matplotlib.pyplot as plt
from datetime import datetime

st.set_page_config(page_title="Sổ Tay Chi Tiêu Cá Nhân", page_icon="📒", layout="wide")


# =====================================================================
# MỤC 0: TRANG TRÍ GIAO DIỆN PASTEL TƯƠI SÁNG & HÀM HỖ TRỢ
# =====================================================================
st.markdown("""
<style>
.stApp {
    background-color: #FAF9FF;
    background-image:
        radial-gradient(circle at 12% 8%, rgba(167, 243, 208, 0.35), transparent 32%),
        radial-gradient(circle at 88% 12%, rgba(254, 215, 170, 0.35), transparent 34%),
        radial-gradient(#D8D4EA 1.1px, transparent 1.1px);
    background-size: 100% 100%, 100% 100%, 24px 24px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #FFFFFF !important;
    border: 1px solid #E5E2F2 !important;
    border-radius: 16px !important;
    box-shadow: 0 3px 12px rgba(30, 36, 51, 0.04) !important;
    padding: 12px !important;
}

.stButton > button {
    background-color: #0F766E !important;
    color: #FFFFFF !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    padding: 0.45rem 1.1rem !important;
}
.stButton > button:hover {
    background-color: #115E59 !important;
}

.pastel-header {
    background-image:
        repeating-linear-gradient(-45deg, rgba(255,255,255,0.48) 0 10px, transparent 10px 20px),
        linear-gradient(125deg, #E2FBF2 0%, #FFF0E3 52%, #F0E8FF 100%);
    border: 1px solid #E4DFF3;
    border-radius: 18px;
    padding: 20px 24px;
    margin-bottom: 14px;
}

.person-chip {
    display: inline-flex;
    align-items: center;
    background-color: #FAF9FF;
    border: 1px solid #E5E2F2;
    border-radius: 14px;
    padding: 4px 12px 4px 6px;
    margin: 3px 6px 3px 0;
    font-size: 14px;
    font-weight: 600;
    color: #1E2433;
}
</style>
""", unsafe_allow_html=True)

BANG_MAU_PASTEL = ["#FB923C", "#38BDF8", "#34D399", "#A78BFA", "#FBBF24", "#F472B6", "#2DD4BF"]
DANH_SACH_THANG = [f"Tháng {i}" for i in range(1, 13)]
DANH_SACH_TUAN = ["Tuần 1", "Tuần 2", "Tuần 3", "Tuần 4"]
MO_TA_TUAN = {
    "Tuần 1": "Ngày 1 – 7",
    "Tuần 2": "Ngày 8 – 14",
    "Tuần 3": "Ngày 15 – 21",
    "Tuần 4": "Ngày 22 – hết tháng",
}


def lay_tuan_hien_tai():
    ngay = datetime.now().day
    if ngay <= 7:
        return "Tuần 1"
    if ngay <= 14:
        return "Tuần 2"
    if ngay <= 21:
        return "Tuần 3"
    return "Tuần 4"


def tao_avatar(ten):
    bang_mau = ["#2BB594", "#F4845F", "#5B8DEF", "#9B72F2", "#EC6FA6", "#E6A23C"]
    ten_sach = ten.strip()
    chu_cai = ten_sach[0].upper() if ten_sach else "?"
    mau = bang_mau[ord(chu_cai) % len(bang_mau)]
    return (
        f"<span style='display:inline-flex;align-items:center;justify-content:center;"
        f"width:26px;height:26px;border-radius:50%;background:{mau};color:#fff;"
        f"font-weight:700;font-size:13px;margin-right:7px;'>{chu_cai}</span>"
    )


def mau_danh_muc(ten_dm):
    if "Ăn" in ten_dm:
        return "#FFF0E6", "#B44618"
    if "Đi" in ten_dm:
        return "#E6F6FE", "#0369A1"
    if "Học" in ten_dm:
        return "#E3FAEE", "#0F7652"
    if "Giải" in ten_dm:
        return "#F3EBFF", "#6D28D9"
    if "Nhà" in ten_dm or "trọ" in ten_dm:
        return "#FEF7DB", "#A16207"
    return "#FCE8F3", "#BE185D"


# =====================================================================
# MỤC 1: KHỞI TẠO DỮ LIỆU CÁ NHÂN BAN ĐẦU
# =====================================================================
try:
    defaults = {
        "tai_khoan": {},
        "nguoi_dung_hien_tai": None,
        "han_muc": {
            "🍔 Ăn uống": 1500000,
            "🛵 Đi lại": 300000,
            "📚 Học tập": 500000,
            "🎮 Giải trí": 400000,
            "🏠 Nhà trọ": 900000,
        },
        "giao_dich": [],
        "nhat_ky": [],
        "ban_chia_tien": [],
        "lich_su_chia_tien": [],
        "hieu_ung_luu": False,
        "thang_chon": f"Tháng {datetime.now().month}",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v
except Exception:
    st.error("Hệ thống lưu trữ dữ liệu tạm thời gặp sự cố. Vui lòng tải lại trang (F5).")
    st.stop()

if st.session_state.hieu_ung_luu:
    st.toast("📒 Đã ghi vào sổ tay cá nhân!", icon="✨")
    st.session_state.hieu_ung_luu = False


# =====================================================================
# MỤC 2: MÀN HÌNH ĐĂNG NHẬP & ĐĂNG KÝ TÀI KHOẢN
# =====================================================================
if st.session_state.nguoi_dung_hien_tai is None:
    st.markdown("""
    <div class='pastel-header'>
        <h2 style='margin:0;color:#1E2433;'>📒 Sổ Tay Chi Tiêu Cá Nhân Sinh Viên</h2>
        <p style='margin:6px 0 0 0;color:#4B5568;font-size:15px;'>
            Ghi chép cá nhân theo tuần &amp; tháng • Giữ vững hạn mức • Chia tiền nhóm khi đi cùng bạn
        </p>
    </div>
    """, unsafe_allow_html=True)

    tab_dn, tab_dk = st.tabs(["🔑 Đăng nhập", "📝 Đăng ký tài khoản"])

    with tab_dn:
        with st.container(border=True):
            dn_ten = st.text_input("Tên đăng nhập:", key="dn_ten")
            dn_mk = st.text_input("Mật khẩu:", type="password", key="dn_mk")
            if st.button("Đăng nhập"):
                ten_chuan = dn_ten.strip().lower()
                tk = st.session_state.tai_khoan.get(ten_chuan)
                if tk and tk["mat_khau"] == dn_mk:
                    st.session_state.nguoi_dung_hien_tai = tk["ten_goc"]
                    st.session_state.hieu_ung_luu = True
                    st.rerun()
                else:
                    st.error("Sai tên đăng nhập hoặc mật khẩu.")

    with tab_dk:
        with st.container(border=True):
            dk_ten = st.text_input("Tên đăng nhập (3–30 ký tự, gồm chữ, số, dấu cách):", key="dk_ten")
            dk_mk = st.text_input("Mật khẩu (tối thiểu 6 ký tự):", type="password", key="dk_mk")
            dk_mk2 = st.text_input("Nhập lại mật khẩu:", type="password", key="dk_mk2")
            if st.button("Tạo tài khoản"):
                ten_sach = dk_ten.strip()
                hop_le = all(ch.isalnum() or ch == " " for ch in ten_sach)
                if len(ten_sach) < 3 or len(ten_sach) > 30 or not hop_le:
                    st.warning("Tên đăng nhập phải từ 3–30 ký tự và chỉ chứa chữ cái, số hoặc dấu cách.")
                elif ten_sach.lower() in st.session_state.tai_khoan:
                    st.warning("Tên đăng nhập này đã được sử dụng, vui lòng chọn tên khác.")
                elif len(dk_mk) < 6:
                    st.warning("Mật khẩu phải có ít nhất 6 ký tự.")
                elif dk_mk != dk_mk2:
                    st.warning("Mật khẩu nhập lại không khớp.")
                else:
                    st.session_state.tai_khoan[ten_sach.lower()] = {"ten_goc": ten_sach, "mat_khau": dk_mk}
                    st.balloons()
                    st.success("Đăng ký thành công! Bạn có thể chuyển sang tab Đăng nhập.")

    st.stop()


# =====================================================================
# MỤC 3: THANH BÊN CÁ NHÂN (TÀI KHOẢN, CHỌN THÁNG & HẠN MỨC CÁ NHÂN)
# =====================================================================
nguoi_dung = st.session_state.nguoi_dung_hien_tai
st.sidebar.markdown(
    f"<div style='display:flex;align-items:center;margin-bottom:8px;'>"
    f"{tao_avatar(nguoi_dung)}<span>Sổ cá nhân của <b>{nguoi_dung}</b></span></div>",
    unsafe_allow_html=True,
)
if st.sidebar.button("🚪 Đăng xuất"):
    st.session_state.nguoi_dung_hien_tai = None
    st.rerun()

st.sidebar.write("---")
idx_thang = DANH_SACH_THANG.index(st.session_state.thang_chon) if st.session_state.thang_chon in DANH_SACH_THANG else 0
thang_chon = st.sidebar.selectbox("📅 Tháng đang xem:", DANH_SACH_THANG, index=idx_thang)
st.session_state.thang_chon = thang_chon

st.sidebar.write("---")
st.sidebar.subheader("🎯 Hạn mức cá nhân trong tháng")
for muc in list(st.session_state.han_muc.keys()):
    gia_tri_moi = st.sidebar.number_input(
        f"{muc} (VNĐ):",
        min_value=0,
        value=int(st.session_state.han_muc[muc]),
        step=50000,
        key=f"hm_{muc}",
    )
    st.session_state.han_muc[muc] = int(gia_tri_moi)

tong_han_muc = sum(st.session_state.han_muc.values())
st.sidebar.caption(f"Tổng hạn mức tháng: **{tong_han_muc:,} đ**")


# =====================================================================
# MỤC 4: TÍNH TOÁN SỐ LIỆU CÁ NHÂN THEO THÁNG, TUẦN & 12 THÁNG
# =====================================================================
gd_thang_nay = [gd for gd in st.session_state.giao_dich if gd["thang"] == thang_chon]
tong_chi_thang = sum(item["tien"] for item in gd_thang_nay)

chi_theo_muc = {muc: 0 for muc in st.session_state.han_muc}
chi_theo_tuan = {t: 0 for t in DANH_SACH_TUAN}
so_gd_tuan = {t: 0 for t in DANH_SACH_TUAN}

for item in gd_thang_nay:
    muc = item["danh_muc"]
    chi_theo_muc[muc] = chi_theo_muc.get(muc, 0) + item["tien"]
    tuan = item.get("tuan", "Tuần 1")
    chi_theo_tuan[tuan] = chi_theo_tuan.get(tuan, 0) + item["tien"]
    so_gd_tuan[tuan] = so_gd_tuan.get(tuan, 0) + 1

muc_nhieu_nhat, tien_max = "Chưa có", 0
for muc, tien in chi_theo_muc.items():
    if tien > tien_max:
        muc_nhieu_nhat, tien_max = muc, tien

so_muc_canh_bao = sum(
    1 for muc, hm in st.session_state.han_muc.items() if hm > 0 and chi_theo_muc.get(muc, 0) >= hm * 0.8
)
chi_theo_thang = {t: sum(gd["tien"] for gd in st.session_state.giao_dich if gd["thang"] == t) for t in DANH_SACH_THANG}


# =====================================================================
# MỤC 5: HEADER SỔ TAY CÁ NHÂN & 3 CHỈ SỐ TỔNG QUAN
# =====================================================================
if tong_chi_thang == 0:
    trang_thai, mau_nhan, mau_chu = "🌱 Tháng mới tinh tươm — Sẵn sàng ghi chép chi tiêu cá nhân!", "#E3FAEE", "#0F7652"
elif so_muc_canh_bao == 0:
    trang_thai, mau_nhan, mau_chu = "🌿 Bạn đang chi tiêu rất kỷ luật — Tiếp tục phát huy nhé!", "#E3FAEE", "#0F7652"
elif so_muc_canh_bao == 1:
    trang_thai, mau_nhan, mau_chu = "🍂 Nhắc nhẹ: Có 1 danh mục sắp chạm hạn mức cá nhân!", "#FEF7DB", "#A16207"
else:
    trang_thai, mau_nhan, mau_chu = "🔥 Cảnh báo: Nhiều danh mục sắp/vượt hạn mức rồi!", "#FFF1F2", "#BE123C"

st.markdown(f"""
<div class='pastel-header'>
    <div style='display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;'>
        <div>
            <h2 style='margin:0;color:#1E2433;'>📒 Sổ Tay Chi Tiêu Cá Nhân — {thang_chon}</h2>
            <p style='margin:4px 0 0 0;color:#4B5568;font-size:14px;'>
                👤 <b>{nguoi_dung}</b> • 🧾 <b>{len(gd_thang_nay)} giao dịch</b> trong tháng
            </p>
        </div>
        <div style='background:{mau_nhan};color:{mau_chu};padding:8px 14px;border-radius:12px;
                    font-size:14px;font-weight:600;border:1px solid rgba(0,0,0,0.06);'>
            {trang_thai}
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

m1, m2, m3 = st.columns(3)
with m1:
    with st.container(border=True):
        st.metric("💰 Tổng chi cá nhân", f"{tong_chi_thang:,} đ")
with m2:
    with st.container(border=True):
        st.metric("📌 Chi nhiều nhất", muc_nhieu_nhat, f"{tien_max:,} đ" if tien_max > 0 else "0 đ")
with m3:
    with st.container(border=True):
        st.metric("⚠️ Danh mục sắp/vượt mức", f"{so_muc_canh_bao} danh mục")

st.write("")


# =====================================================================
# MỤC 6: 5 TAB CHỨC NĂNG CHÍNH
# =====================================================================
tab_nhap, tab_lich_su, tab_thang_tuan, tab_bao_cao, tab_chia_tien = st.tabs([
    "✍️ Nhập chi",
    "📖 Lịch sử & Sửa/Xóa",
    "🗓️ Tháng & Tuần",
    "📊 Báo cáo cá nhân",
    "🤝 Chia tiền nhóm",
])


# ---------------------------------------------------------------------
# TAB 1: NHẬP KHOẢN CHI CÁ NHÂN (CHỌN TUẦN & DANH MỤC ICON)
# ---------------------------------------------------------------------
with tab_nhap:
    with st.container(border=True):
        st.subheader(f"✍️ Ghi khoản chi cá nhân ({thang_chon})")
        col1, col2 = st.columns(2)

        with col1:
            tuan_nhap = st.selectbox(
                "Tuần chi tiêu:",
                DANH_SACH_TUAN,
                index=DANH_SACH_TUAN.index(lay_tuan_hien_tai()),
                format_func=lambda t: f"{t} ({MO_TA_TUAN[t]})",
            )
            lua_chon_dm = list(st.session_state.han_muc.keys()) + ["➕ Thêm danh mục tùy chỉnh..."]
            danh_muc_chon = st.selectbox("Danh mục phân loại:", lua_chon_dm)

            ten_dm_moi, hm_dm_moi = "", 500000
            if danh_muc_chon == "➕ Thêm danh mục tùy chỉnh...":
                ten_dm_moi = st.text_input("Tên danh mục mới (ví dụ: ☕ Cà phê):")
                hm_dm_moi = st.number_input("Hạn mức tháng (VNĐ):", min_value=0, value=500000, step=50000)

        with col2:
            khoan_chi = st.text_input("Nội dung chi (ví dụ: Cơm trưa, Đổ xăng, In tài liệu):")
            so_tien = st.number_input("Số tiền (VNĐ):", min_value=0, step=1000)

        if st.button("💾 Lưu vào sổ tay"):
            dm_luu = ten_dm_moi.strip() if danh_muc_chon == "➕ Thêm danh mục tùy chỉnh..." else danh_muc_chon
            if dm_luu == "" or khoan_chi.strip() == "" or so_tien <= 0:
                st.warning("Vui lòng điền đầy đủ nội dung, danh mục và số tiền lớn hơn 0.")
            else:
                if dm_luu not in st.session_state.han_muc:
                    st.session_state.han_muc[dm_luu] = int(hm_dm_moi)
                now_str = datetime.now().strftime("%H:%M · %d/%m/%Y")
                st.session_state.giao_dich.append({
                    "thang": thang_chon,
                    "tuan": tuan_nhap,
                    "khoan": khoan_chi.strip(),
                    "danh_muc": dm_luu,
                    "tien": int(so_tien),
                    "thoi_gian": now_str,
                })
                st.session_state.nhat_ky.append({
                    "thoi_gian": now_str,
                    "thao_tac": "Thêm mới",
                    "chi_tiet": f"[{thang_chon} · {tuan_nhap}] Chi {int(so_tien):,} đ cho '{khoan_chi.strip()}' ({dm_luu})",
                })
                st.session_state.hieu_ung_luu = True
                st.rerun()


# ---------------------------------------------------------------------
# TAB 2: LỊCH SỬ CÁ NHÂN, LỌC THEO TUẦN, SỬA / XÓA & NHẬT KÝ
# ---------------------------------------------------------------------
with tab_lich_su:
    vi_tri_thang = [i for i, gd in enumerate(st.session_state.giao_dich) if gd["thang"] == thang_chon]

    if not vi_tri_thang:
        with st.container(border=True):
            st.markdown(
                f"<div style='text-align:center;padding:18px;'><div style='font-size:36px;'>📭</div>"
                f"<h4 style='margin:6px 0;color:#1E2433;'>Trang sổ {thang_chon} đang trống</h4>"
                f"<p style='margin:0;color:#64748B;'>Chuyển sang tab <b>✍️ Nhập chi</b> để ghi khoản đầu tiên nhé!</p></div>",
                unsafe_allow_html=True,
            )
    else:
        with st.container(border=True):
            c_h1, c_h2 = st.columns([2, 1])
            c_h1.subheader(f"📖 Các khoản đã ghi ({thang_chon})")
            loc_tuan = c_h2.selectbox("Lọc theo tuần:", ["Tất cả các tuần"] + DANH_SACH_TUAN)

            vi_tri_loc = [
                idx for idx in vi_tri_thang
                if loc_tuan == "Tất cả các tuần" or st.session_state.giao_dich[idx].get("tuan", "Tuần 1") == loc_tuan
            ]
            for stt, idx in enumerate(vi_tri_loc, start=1):
                gd = st.session_state.giao_dich[idx]
                bg_dm, txt_dm = mau_danh_muc(gd["danh_muc"])
                st.markdown(
                    f"<div style='display:flex;justify-content:space-between;align-items:center;"
                    f"padding:9px 10px;border-bottom:1px solid #EEF0F7;'>"
                    f"<div><b>#{stt}</b> &bull; <b>{gd['khoan']}</b> "
                    f"<span style='background:{bg_dm};color:{txt_dm};padding:2px 9px;border-radius:8px;font-size:13px;font-weight:600;'>{gd['danh_muc']}</span> "
                    f"<span style='color:#64748B;font-size:12px;'>· {gd.get('tuan', 'Tuần 1')}</span></div>"
                    f"<div style='text-align:right;'><b style='color:#C2410C;'>{gd['tien']:,} đ</b><br>"
                    f"<span style='font-size:12px;color:#64748B;'>{gd['thoi_gian']}</span></div></div>",
                    unsafe_allow_html=True,
                )

        st.write("")
        with st.container(border=True):
            st.subheader("✏️ Sửa hoặc Xóa giao dịch")
            nhan_gd = [
                f"#{stt} - [{st.session_state.giao_dich[idx].get('tuan', 'Tuần 1')}] {st.session_state.giao_dich[idx]['khoan']} ({st.session_state.giao_dich[idx]['tien']:,} đ)"
                for stt, idx in enumerate(vi_tri_thang, start=1)
            ]
            chon_sua = st.selectbox("Chọn giao dịch muốn chỉnh sửa / xóa:", nhan_gd)
            idx_that = vi_tri_thang[nhan_gd.index(chon_sua)]
            gd_cu = st.session_state.giao_dich[idx_that]

            cs1, cs2 = st.columns(2)
            with cs1:
                tuan_cu = gd_cu.get("tuan", "Tuần 1")
                sua_tuan = st.selectbox("Sửa tuần:", DANH_SACH_TUAN, index=DANH_SACH_TUAN.index(tuan_cu) if tuan_cu in DANH_SACH_TUAN else 0)
                ds_dm = list(st.session_state.han_muc.keys())
                sua_dm = st.selectbox("Sửa danh mục:", ds_dm, index=ds_dm.index(gd_cu["danh_muc"]) if gd_cu["danh_muc"] in ds_dm else 0)
            with cs2:
                sua_khoan = st.text_input("Sửa nội dung chi:", value=gd_cu["khoan"])
                sua_tien = st.number_input("Sửa số tiền (VNĐ):", min_value=1000, value=int(gd_cu["tien"]), step=1000)

            b1, b2 = st.columns(2)
            if b1.button("✅ Cập nhật chỉnh sửa"):
                if sua_khoan.strip() == "":
                    st.warning("Nội dung chi không được để trống.")
                else:
                    now_str = datetime.now().strftime("%H:%M · %d/%m/%Y")
                    st.session_state.giao_dich[idx_that] = {
                        "thang": thang_chon,
                        "tuan": sua_tuan,
                        "khoan": sua_khoan.strip(),
                        "danh_muc": sua_dm,
                        "tien": int(sua_tien),
                        "thoi_gian": now_str,
                    }
                    st.session_state.nhat_ky.append({
                        "thoi_gian": now_str,
                        "thao_tac": "Chỉnh sửa",
                        "chi_tiet": f"Sửa '{gd_cu['khoan']}' ({gd_cu['tien']:,} đ) ➡️ '{sua_khoan.strip()}' ({int(sua_tien):,} đ, {sua_tuan})",
                    })
                    st.toast("✅ Đã cập nhật giao dịch!")
                    st.rerun()

            if b2.button("🗑️ Xóa giao dịch này"):
                now_str = datetime.now().strftime("%H:%M · %d/%m/%Y")
                st.session_state.nhat_ky.append({
                    "thoi_gian": now_str,
                    "thao_tac": "Xóa",
                    "chi_tiet": f"Đã xóa khoản '{gd_cu['khoan']}' ({gd_cu['tien']:,} đ)",
                })
                st.session_state.giao_dich.pop(idx_that)
                st.toast("🗑️ Đã xóa giao dịch!")
                st.rerun()

    st.write("")
    with st.container(border=True):
        st.subheader("🕒 Nhật ký thêm & chỉnh sửa")
        if not st.session_state.nhat_ky:
            st.write("Chưa có lịch sử thay đổi nào.")
        else:
            for log in reversed(st.session_state.nhat_ky):
                st.write(f"• **[{log['thoi_gian']}]** — **{log['thao_tac']}**: {log['chi_tiet']}")


# ---------------------------------------------------------------------
# TAB 3: THÁNG & TUẦN (THEO DÕI 4 TUẦN TRONG THÁNG & 12 THÁNG TRONG NĂM)
# ---------------------------------------------------------------------
with tab_thang_tuan:
    che_do = st.radio("Chế độ xem:", ["📅 Các tuần trong tháng", "🗓️ Tổng quan 12 tháng"], horizontal=True)

    if che_do == "📅 Các tuần trong tháng":
        cols_tuan = st.columns(4)
        for i, tuan in enumerate(DANH_SACH_TUAN):
            with cols_tuan[i]:
                with st.container(border=True):
                    tien_t = chi_theo_tuan[tuan]
                    pct = (tien_t / tong_chi_thang * 100) if tong_chi_thang > 0 else 0
                    st.markdown(f"**{tuan}** · <span style='color:#64748B;font-size:12px;'>{MO_TA_TUAN[tuan]}</span>", unsafe_allow_html=True)
                    st.metric(f"{so_gd_tuan[tuan]} giao dịch", f"{tien_t:,} đ", f"{pct:.0f}% tháng")

        tuan_xem = st.selectbox("Xem chi tiết giao dịch của:", ["Tất cả 4 tuần"] + DANH_SACH_TUAN)
        ds_tuan = [gd for gd in gd_thang_nay if tuan_xem == "Tất cả 4 tuần" or gd.get("tuan", "Tuần 1") == tuan_xem]
        with st.container(border=True):
            if not ds_tuan:
                st.info("Chưa có khoản chi nào trong khoảng thời gian này.")
            else:
                for gd in ds_tuan:
                    st.write(f"• **{gd.get('tuan', 'Tuần 1')}** | {gd['danh_muc']} — **{gd['khoan']}**: `{gd['tien']:,} đ` ({gd['thoi_gian']})")
    else:
        with st.container(border=True):
            st.subheader("🗓️ Biểu đồ chi tiêu 12 tháng trong năm")
            fig_y, ax_y = plt.subplots(figsize=(9, 3.2))
            ds_t = [f"T{i}" for i in range(1, 13)]
            gt_t = [chi_theo_thang[t] for t in DANH_SACH_THANG]
            mau_cot = ["#0F766E" if t == thang_chon else "#A78BFA" for t in DANH_SACH_THANG]
            ax_y.bar(ds_t, gt_t, color=mau_cot, edgecolor="#FFFFFF")
            ax_y.set_ylabel("VNĐ")
            st.pyplot(fig_y)

        cols_m = st.columns(4)
        for i, thang in enumerate(DANH_SACH_THANG):
            with cols_m[i % 4]:
                with st.container(border=True):
                    st.write(f"**{thang}**" + (" ✨" if thang == thang_chon else ""))
                    st.write(f"**{chi_theo_thang[thang]:,} đ**")
                    if st.button(f"Mở {thang}", key=f"mo_{thang}"):
                        st.session_state.thang_chon = thang
                        st.rerun()


# ---------------------------------------------------------------------
# TAB 4: BÁO CÁO CÁ NHÂN (BIỂU ĐỒ PASTEL & HẠN MỨC THEO NGÀY)
# ---------------------------------------------------------------------
with tab_bao_cao:
    with st.container(border=True):
        tb_gd = tong_chi_thang / len(gd_thang_nay) if gd_thang_nay else 0
        ty_le_tong = (tong_chi_thang / tong_han_muc * 100) if tong_han_muc > 0 else 0
        st.subheader(f"👤 Báo cáo cá nhân của {nguoi_dung} ({thang_chon})")
        r1, r2, r3 = st.columns(3)
        r1.metric("Tỷ lệ dùng tổng hạn mức", f"{ty_le_tong:.0f}%")
        r2.metric("Trung bình / lần chi", f"{tb_gd:,.0f} đ")
        r3.metric("Ngân sách còn lại", f"{tong_han_muc - tong_chi_thang:,} đ")

    if tong_chi_thang > 0:
        c_bd1, c_bd2 = st.columns(2)
        with c_bd1:
            with st.container(border=True):
                st.write("#### 🍩 Tỷ lệ chi tiêu theo danh mục")
                nhan_ve = [m for m, t in chi_theo_muc.items() if t > 0]
                tien_ve = [t for t in chi_theo_muc.values() if t > 0]
                fig1, ax1 = plt.subplots()
                ax1.pie(
                    tien_ve,
                    labels=nhan_ve,
                    autopct="%1.1f%%",
                    colors=BANG_MAU_PASTEL[:len(nhan_ve)],
                    startangle=90,
                    wedgeprops={"edgecolor": "#FFFFFF", "linewidth": 2, "width": 0.45},
                )
                st.pyplot(fig1)

        with c_bd2:
            with st.container(border=True):
                st.write("#### 📊 Chi tiêu cá nhân theo từng tuần")
                fig2, ax2 = plt.subplots()
                ax2.bar(DANH_SACH_TUAN, [chi_theo_tuan[t] for t in DANH_SACH_TUAN], color=BANG_MAU_PASTEL[:4], edgecolor="#FFFFFF")
                ax2.set_ylabel("VNĐ")
                st.pyplot(fig2)
    else:
        with st.container(border=True):
            st.info(f"Chưa có giao dịch cá nhân nào trong {thang_chon} để vẽ biểu đồ.")

    st.subheader(f"🎯 Tình hình hạn mức & gợi ý chi mỗi ngày ({thang_chon})")
    ngay_con_lai = max(1, 30 - datetime.now().day + 1)

    for ten_muc, hm in st.session_state.han_muc.items():
        with st.container(border=True):
            da_tieu = chi_theo_muc.get(ten_muc, 0)
            con_lai = hm - da_tieu
            ty_le = (da_tieu / hm) if hm > 0 else 0
            st.write(f"**{ten_muc}** — Đã chi **{da_tieu:,} đ** / Hạn mức **{hm:,} đ**")
            st.progress(min(ty_le, 1.0))

            if hm > 0 and da_tieu >= hm:
                st.error(f"🚨 Đã VƯỢT HẠN MỨC! Nên tạm dừng chi mục {ten_muc} trong {ngay_con_lai} ngày còn lại.")
            elif hm > 0 and da_tieu >= hm * 0.8:
                st.warning(f"⚠️ Đã dùng trên 80% hạn mức! Còn {ngay_con_lai} ngày, tối đa **{con_lai / ngay_con_lai:,.0f} đ/ngày**.")
            else:
                tb_ngay = con_lai / ngay_con_lai if con_lai > 0 else 0
                st.info(f"✅ An toàn: Còn {ngay_con_lai} ngày, có thể chi trung bình **{tb_ngay:,.0f} đ/ngày**.")


# ---------------------------------------------------------------------
# TAB 5: CHIA TIỀN NHÓM (CHỈ NHẬP TÊN BẠN ĐI CÙNG TẠI TAB NÀY)
# ---------------------------------------------------------------------
with tab_chia_tien:
    with st.container(border=True):
        st.subheader("👥 Nhập thêm tên người đi cùng để chia tiền")
        c_add1, c_add2 = st.columns([3, 1])
        ten_ban_moi = c_add1.text_input("Tên bạn đi cùng (ví dụ: Nam, Linh, Tuấn):", label_visibility="collapsed", placeholder="Nhập tên bạn đi cùng (VD: Nam, Linh)...")
        if c_add2.button("➕ Thêm người"):
            ten_sach = ten_ban_moi.strip()
            ds_hien_co = [nguoi_dung.lower()] + [b.lower() for b in st.session_state.ban_chia_tien]
            if ten_sach == "":
                st.warning("Vui lòng nhập tên người muốn thêm.")
            elif ten_sach.lower() in ds_hien_co:
                st.warning("Tên này đã có trong danh sách chia tiền.")
            else:
                st.session_state.ban_chia_tien.append(ten_sach)
                st.rerun()

        ds_chia_tien = [nguoi_dung] + st.session_state.ban_chia_tien
        html_nguoi = "".join(
            f"<span class='person-chip'>{tao_avatar(tv)}{tv}{' (Bạn)' if tv == nguoi_dung else ''}</span>"
            for tv in ds_chia_tien
        )
        st.markdown(html_nguoi, unsafe_allow_html=True)

        if st.session_state.ban_chia_tien:
            nguoi_xoa = st.selectbox("Xóa bớt tên khỏi danh sách chia tiền (nếu cần):", ["(Không xóa)"] + st.session_state.ban_chia_tien)
            if nguoi_xoa != "(Không xóa)" and st.button("🗑️ Xóa người này"):
                st.session_state.ban_chia_tien.remove(nguoi_xoa)
                st.rerun()

    st.write("")
    with st.container(border=True):
        st.subheader("🤝 Tính toán chia đều khoản mua chung")
        ten_khoan_chung = st.text_input("Tên khoản mua chung (ví dụ: Ăn lẩu, Trà sữa nhóm):")
        tong_tien_chung = st.number_input("Tổng số tiền hóa đơn (VNĐ):", min_value=0, step=1000)
        nguoi_tra = st.selectbox("Người đã ứng tiền trả trước:", ds_chia_tien)
        khong_tham_gia = st.multiselect("Chọn người KHÔNG tham gia khoản này (nếu có):", ds_chia_tien)

        tham_gia = [tv for tv in ds_chia_tien if tv not in khong_tham_gia]
        if not tham_gia:
            st.error("Bạn đã loại trừ tất cả mọi người! Phải có ít nhất 1 người tham gia.")
        elif tong_tien_chung > 0:
            tien_moi_nguoi = tong_tien_chung / len(tham_gia)
            st.info(f"👥 **{len(tham_gia)} người tham gia** ({', '.join(tham_gia)}) ➡️ Mỗi người: **{tien_moi_nguoi:,.0f} đ**")

            for tv in tham_gia:
                if tv != nguoi_tra:
                    st.markdown(
                        f"<div style='margin:6px 0;'>{tao_avatar(tv)}<b>{tv}</b> cần trả cho "
                        f"{tao_avatar(nguoi_tra)}<b>{nguoi_tra}</b>: <b style='color:#C2410C;'>{tien_moi_nguoi:,.0f} đ</b></div>",
                        unsafe_allow_html=True,
                    )

            if st.button("📌 Lưu kết quả chia tiền"):
                if ten_khoan_chung.strip() == "":
                    st.warning("Vui lòng nhập tên khoản mua chung.")
                else:
                    st.session_state.lich_su_chia_tien.append({
                        "khoan": ten_khoan_chung.strip(),
                        "tong": int(tong_tien_chung),
                        "nguoi_tra": nguoi_tra,
                        "tham_gia": ", ".join(tham_gia),
                        "moi_nguoi": int(tien_moi_nguoi),
                    })
                    st.session_state.hieu_ung_luu = True
                    st.rerun()

    if st.session_state.lich_su_chia_tien:
        st.write("")
        with st.container(border=True):
            st.subheader("📑 Các khoản đã chia gần đây")
            for item in reversed(st.session_state.lich_su_chia_tien):
                st.write(
                    f"• **{item['khoan']}** (Tổng {item['tong']:,} đ — **{item['nguoi_tra']}** trả trước) | "
                    f"Tham gia: *{item['tham_gia']}* ➡️ Mỗi người **{item['moi_nguoi']:,} đ**"
                )
