import calendar
import html
import re
from datetime import datetime

import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import streamlit as st

BANG_MAU = ["#FB8C5B", "#38BDF8", "#34D399", "#A78BFA", "#FBBF24", "#F472B6", "#2DD4BF"]
DANH_SACH_THANG = [f"Tháng {i}" for i in range(1, 13)]
DANH_SACH_TUAN = ["Tuần 1", "Tuần 2", "Tuần 3", "Tuần 4"]
MO_TA_TUAN = {
    "Tuần 1": "Ngày 1–7",
    "Tuần 2": "Ngày 8–14",
    "Tuần 3": "Ngày 15–21",
    "Tuần 4": "Ngày 22–cuối tháng",
}


def esc(chuoi):
    return html.escape(str(chuoi))


def bo_emoji(van_ban):
    sach = re.sub(r"[\U00010000-\U0010ffff\u2600-\u27bf\ufe0f]", "", str(van_ban)).strip()
    return sach if sach else str(van_ban)


def lay_tuan_hien_tai():
    return DANH_SACH_TUAN[min(3, (datetime.now().day - 1) // 7)]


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
# TỔNG HỢP SỐ LIỆU, HEADER & 3 THẺ KPI
# =====================================================================
def tong_hop_so_lieu(giao_dich, han_muc, thang_chon, nam_chon, nam_hien_tai):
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

    return {
        "gd_thang_nay": gd_thang_nay,
        "tong_chi_thang": tong_chi_thang,
        "chi_theo_muc": chi_theo_muc,
        "chi_theo_tuan": chi_theo_tuan,
        "so_gd_tuan": so_gd_tuan,
        "muc_chi_nhieu_nhat": muc_chi_nhieu_nhat,
        "tien_lon_nhat": tien_lon_nhat,
        "so_muc_canh_bao": so_muc_canh_bao,
        "chi_12_thang": chi_12_thang,
    }


def hien_thi_header_va_kpi(nguoi_dung_safe, thang_chon, nam_chon, so_lieu):
    tong_chi_thang = so_lieu["tong_chi_thang"]
    so_muc_canh_bao = so_lieu["so_muc_canh_bao"]
    gd_thang_nay = so_lieu["gd_thang_nay"]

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
            st.metric("📌 Chi nhiều nhất", so_lieu["muc_chi_nhieu_nhat"], f"{so_lieu['tien_lon_nhat']:,} đ")
    with cot_kpi3:
        with st.container(border=True):
            st.metric("⚠️ Danh mục sắp/vượt mức", f"{so_muc_canh_bao} danh mục")
    st.write("")


# =====================================================================
# TAB 3: BÁO CÁO CÁ NHÂN (THÁNG / TUẦN + SO SÁNH 12 THÁNG & 4 TUẦN)
# =====================================================================
def hien_thi_tab_bao_cao(nguoi_dung, thang_chon, nam_chon, hom_nay, han_muc, tong_han_muc, so_lieu):
    gd_thang_nay = so_lieu["gd_thang_nay"]
    tong_chi_thang = so_lieu["tong_chi_thang"]
    chi_theo_muc = so_lieu["chi_theo_muc"]
    chi_theo_tuan = so_lieu["chi_theo_tuan"]
    so_gd_tuan = so_lieu["so_gd_tuan"]
    chi_12_thang = so_lieu["chi_12_thang"]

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