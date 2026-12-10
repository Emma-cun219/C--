import secrets
from datetime import datetime

import streamlit as st

from bieu_do import (
    BANG_MAU,
    DANH_SACH_TUAN,
    MO_TA_TUAN,
    esc,
    lay_tuan_hien_tai,
    ve_bieu_do_cot,
)


def ghi_nhat_ky(nhat_ky, du_lieu_he_thong, luu_du_lieu_fn, thao_tac, chi_tiet, hien_toast=False):
    nhat_ky.append({
        "thoi_gian": datetime.now().strftime("%H:%M · %d/%m/%Y"),
        "thao_tac": thao_tac,
        "chi_tiet": chi_tiet,
    })
    luu_du_lieu_fn(du_lieu_he_thong)
    if hien_toast:
        st.session_state.hieu_ung_luu = True


# =====================================================================
# TAB 1: NHẬP KHOẢN CHI CÁ NHÂN (BỌC ST.FORM TỰ XÓA Ô SAU KHI LƯU)
# =====================================================================
def hien_thi_tab_nhap_chi(tk_id, thang_chon, nam_chon, han_muc, giao_dich, nhat_ky, du_lieu_he_thong, luu_du_lieu_fn):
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
                    nhat_ky,
                    du_lieu_he_thong,
                    luu_du_lieu_fn,
                    "Thêm mới",
                    f"[{thang_chon}/{nam_chon} · {tuan_nhap}] Chi {int(so_tien):,} đ cho '{khoan_chi.strip()}' ({danh_muc_chon})",
                    hien_toast=True,
                )
                st.rerun()


# =====================================================================
# TAB 2: LỊCH SỬ (TÌM KIẾM + LỌC DANH MỤC/TUẦN), SỬA/XÓA & NHẬT KÝ
# =====================================================================
def hien_thi_tab_lich_su(
    tk_id,
    thang_chon,
    nam_chon,
    nam_hien_tai,
    han_muc,
    giao_dich,
    nhat_ky,
    du_lieu_he_thong,
    luu_du_lieu_fn,
    mau_danh_muc_fn,
):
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
                    bg_dm, txt_dm = mau_danh_muc_fn(gd["danh_muc"])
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
                            nhat_ky,
                            du_lieu_he_thong,
                            luu_du_lieu_fn,
                            "Chỉnh sửa",
                            f"Sửa '{gd_cu['khoan']}' ({gd_cu['tien']:,} đ) ➡️ '{sua_khoan.strip()}' ({int(sua_tien):,} đ, {sua_tuan})",
                            hien_toast=True,
                        )
                        st.rerun()

                if b_xoa.button("🗑️ Xóa khoản này", type="secondary", use_container_width=True, key=f"btn_del_{tk_id}"):
                    gd_bi_xoa = giao_dich.pop(idx_that)
                    ghi_nhat_ky(
                        nhat_ky,
                        du_lieu_he_thong,
                        luu_du_lieu_fn,
                        "Xóa",
                        f"Đã xóa '{gd_bi_xoa['khoan']}' ({gd_bi_xoa['tien']:,} đ)",
                        hien_toast=True,
                    )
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


# =====================================================================
# TAB 4: CHIA TIỀN NHÓM (+ TỰ GHI SỔ CÁ NHÂN & BIỂU ĐỒ ỨNG TIỀN)
# =====================================================================
def hien_thi_tab_chia_tien(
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
    luu_du_lieu_fn,
    tao_avatar_fn,
):
    ds_chia_tien = [nguoi_dung] + ban_chia_tien

    if st.session_state.reset_ct:
        st.session_state[f"ct_ten_{tk_id}"] = ""
        st.session_state[f"ct_tong_{tk_id}"] = 0
        st.session_state[f"ct_loai_{tk_id}"] = []
        st.session_state.reset_ct = False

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
                    luu_du_lieu_fn(du_lieu_he_thong)
                    st.toast(f"Đã thêm {ten_ban_sach}!", icon="👥")
                    st.rerun()

            html_tv = "".join(
                f"<span class='person-chip'>{tao_avatar_fn(tv)}{esc(tv)}"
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
                        ghi_nhat_ky(
                            nhat_ky,
                            du_lieu_he_thong,
                            luu_du_lieu_fn,
                            "Xóa thành viên",
                            f"Đã xóa '{nguoi_xoa}' khỏi danh sách chia tiền",
                        )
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
                            f"<div style='margin:5px 0;font-size:14px;'>{tao_avatar_fn(tv)}<b>{esc(tv)}</b> trả cho "
                            f"{tao_avatar_fn(nguoi_tra)}<b>{esc(nguoi_tra)}</b>: "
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
                                nhat_ky,
                                du_lieu_he_thong,
                                luu_du_lieu_fn,
                                "Chia tiền & Ghi sổ",
                                f"[{thang_chon}/{nam_chon} · {tuan_ghi_so}] Ghi phần chia '{ten_khoan_chung.strip()}' ({tien_moi_nguoi:,} đ, {dm_ghi_so})",
                                hien_toast=True,
                            )
                        else:
                            luu_du_lieu_fn(du_lieu_he_thong)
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