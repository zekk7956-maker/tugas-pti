import pandas as pd
import streamlit as st

st.set_page_config(page_title="Kalkulator IPS & IPK", page_icon="🎓", layout="centered")

# Skala nilai umum perguruan tinggi di Indonesia
BOBOT = {"A": 4.0, "A-": 3.7, "B+": 3.3, "B": 3.0, "B-": 2.7,
         "C+": 2.3, "C": 2.0, "D": 1.0, "E": 0.0}


def predikat(ip: float) -> str:
    if ip >= 3.51:
        return "Cum Laude / Dengan Pujian"
    if ip >= 3.0:
        return "Sangat Memuaskan"
    if ip >= 2.5:
        return "Memuaskan"
    if ip >= 2.0:
        return "Cukup"
    return "Perlu Peningkatan"


def hitung_ips(df: pd.DataFrame):
    df = df.dropna(subset=["SKS", "Nilai"]).copy()
    df = df[df["SKS"] > 0]
    if df.empty:
        return None, 0, 0.0
    df["Bobot"] = df["Nilai"].map(BOBOT)
    df["Mutu"] = df["SKS"] * df["Bobot"]
    total_sks = int(df["SKS"].sum())
    total_mutu = float(df["Mutu"].sum())
    return df, total_sks, total_mutu / total_sks


st.title("🎓 Kalkulator IPS & IPK")
st.caption("Hitung Indeks Prestasi Semester dan Indeks Prestasi Kumulatif.")

tab_ips, tab_ipk = st.tabs(["IPS (per semester)", "IPK (kumulatif)"])

# ---------------- TAB IPS ----------------
with tab_ips:
    st.subheader("Hitung IPS")
    st.write("Isi mata kuliah, SKS, dan nilai huruf. Tambah baris dengan tombol + di tabel.")

    awal = pd.DataFrame({
        "Mata Kuliah": ["Pemrograman", "Logika Matematika", "Pancasila"],
        "SKS": [3, 3, 2],
        "Nilai": ["A", "B+", "A-"],
    })

    tabel = st.data_editor(
        awal,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "Mata Kuliah": st.column_config.TextColumn("Mata Kuliah"),
            "SKS": st.column_config.NumberColumn("SKS", min_value=1, max_value=6, step=1),
            "Nilai": st.column_config.SelectboxColumn("Nilai", options=list(BOBOT.keys())),
        },
        key="tabel_ips",
    )

    if st.button("Hitung IPS", type="primary"):
        hasil, total_sks, ips = hitung_ips(tabel)
        if hasil is None:
            st.warning("Isi minimal satu mata kuliah dengan SKS dan nilai.")
        else:
            c1, c2, c3 = st.columns(3)
            c1.metric("IPS", f"{ips:.2f}")
            c2.metric("Total SKS", total_sks)
            c3.metric("Predikat", predikat(ips))
            st.dataframe(
                hasil[["Mata Kuliah", "SKS", "Nilai", "Bobot", "Mutu"]],
                use_container_width=True,
                hide_index=True,
            )
            st.progress(min(ips / 4.0, 1.0))

    with st.expander("Skala nilai yang dipakai"):
        st.table(pd.DataFrame({"Nilai": list(BOBOT.keys()), "Bobot": list(BOBOT.values())}))

# ---------------- TAB IPK ----------------
with tab_ipk:
    st.subheader("Hitung IPK")
    st.write("Masukkan IPS dan total SKS tiap semester.")

    awal_ipk = pd.DataFrame({
        "Semester": [1, 2],
        "SKS": [20, 21],
        "IPS": [3.50, 3.60],
    })

    tabel_ipk = st.data_editor(
        awal_ipk,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "Semester": st.column_config.NumberColumn("Semester", min_value=1, step=1),
            "SKS": st.column_config.NumberColumn("SKS", min_value=1, step=1),
            "IPS": st.column_config.NumberColumn("IPS", min_value=0.0, max_value=4.0, step=0.01, format="%.2f"),
        },
        key="tabel_ipk",
    )

    if st.button("Hitung IPK", type="primary"):
        d = tabel_ipk.dropna(subset=["SKS", "IPS"])
        d = d[d["SKS"] > 0]
        if d.empty:
            st.warning("Isi minimal satu semester.")
        else:
            total_sks = int(d["SKS"].sum())
            ipk = float((d["SKS"] * d["IPS"]).sum() / total_sks)
            c1, c2, c3 = st.columns(3)
            c1.metric("IPK", f"{ipk:.2f}")
            c2.metric("Total SKS", total_sks)
            c3.metric("Predikat", predikat(ipk))
            st.line_chart(d.set_index("Semester")["IPS"])

            st.divider()
            st.write("**Simulasi target IPK**")
            target = st.slider("Target IPK akhir", 2.0, 4.0, 3.5, 0.01)
            sisa = st.number_input("Sisa SKS yang akan diambil", min_value=1, value=60, step=1)
            perlu = (target * (total_sks + sisa) - ipk * total_sks) / sisa
            if perlu > 4.0:
                st.error(f"Rata-rata IPS yang dibutuhkan {perlu:.2f} (>4.00), target belum tercapai.")
            else:
                st.info(f"Kamu perlu rata-rata IPS **{max(perlu, 0):.2f}** di sisa {sisa} SKS.")

st.caption("Dibuat dengan Streamlit • Tugas PTI 12")
