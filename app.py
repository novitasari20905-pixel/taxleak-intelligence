import io
import pandas as pd
import plotly.express as px
import streamlit as st
from tax_engine import (
    analyze_tax_leakage,
    forecast_pad_revenue,
    get_sample_pad_datasets,
)

st.set_page_config(
    page_title="TAXLEAK INTELLIGENCE - Audit Potensi Kebocoran Pajak",
    page_icon="🏛️",
    layout="wide"
)

st.title("🏛️ TAXLEAK INTELLIGENCE")
st.caption("Sistem Audit Potensi Kebocoran Pajak, Analisis PAD, Deteksi Ketidakwajaran & Prediksi Pendapatan")

# --- PANDUAN PENGGUNAAN SINGKAT ---
with st.expander("📖 Panduan Penggunaan Singkat (Klik untuk membuka)", expanded=False):
    p1, p2, p3 = st.columns(3)
    with p1:
        st.markdown("**1️⃣ Pilih atau Unduh Data PAD**")
        st.write(
            "Gunakan **Mode Uji Coba** untuk langsung menguji simulasi data pajak daerah, "
            "atau unduh format `.xlsx` sampel untuk diisi data wajib pajak daerah Anda."
        )
    with p2:
        st.markdown("**2️⃣ Analisis Tax Gap & Anomali**")
        st.write(
            "Sistem membandingkan **Estimasi Potensi Riil** vs **Realisasi Setoran** serta menjalankan "
            "**Isolation Forest & Z-Score** untuk menandai wajib pajak berisiko tinggi."
        )
    with p3:
        st.markdown("**3️⃣ Proyeksi PAD & Ekspor Kertas Kerja**")
        st.write(
            "Pantau prediksi penerimaan bulan berikutnya di Tab 3 dan unduh **Kertas Kerja Audit Pajak (.xlsx)** "
            "di Tab 4 sebagai dasar pemeriksaan lapangan."
        )

# --- SIDEBAR: SUMBER DATA ---
with st.sidebar:
    st.header("📂 Sumber Data Pajak Daerah")
    sumber = st.radio(
        "Pilih Sumber Data:",
        ["Mode Uji Coba (Data Sampel)", "Unggah File Sendiri (.csv / .xlsx)"]
    )

    st.divider()
    horizon_prediksi = st.slider("Horizon Prediksi Pendapatan (Bulan):", min_value=1, max_value=6, value=3)

df_raw = None

# --- PANEL UJI COBA & DOWNLOAD SAMPEL DI DASHBOARD ---
if sumber == "Mode Uji Coba (Data Sampel)":
    samples = get_sample_pad_datasets()

    with st.container(border=True):
        st.subheader("🧪 Mode Uji Coba & Download Data Sampel PAD Siap Pakai")
        c_sel, c_dl1, c_dl2 = st.columns([2, 1, 1])

        with c_sel:
            skenario = st.selectbox(
                "Pilih Skenario Data Uji Coba:",
                list(samples.keys())
            )

        keys = list(samples.keys())
        buf_a = io.BytesIO()
        samples[keys[0]].to_excel(buf_a, index=False, engine="openpyxl")

        buf_b = io.BytesIO()
        samples[keys[1]].to_excel(buf_b, index=False, engine="openpyxl")

        with c_dl1:
            st.write("")
            st.download_button(
                label="📥 Unduh Sampel A (Kebocoran)",
                data=buf_a.getvalue(),
                file_name="sampel_pad_indikasi_kebocoran.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

        with c_dl2:
            st.write("")
            st.download_button(
                label="📥 Unduh Sampel B (Patuh)",
                data=buf_b.getvalue(),
                file_name="sampel_pad_optimal_patuh.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True
            )

    df_raw = samples[skenario]

else:
    with st.sidebar:
        uploaded_file = st.file_uploader("Unggah Data Realisasi Pajak (.csv / .xlsx)", type=["csv", "xlsx"])
        if uploaded_file:
            df_raw = (
                pd.read_csv(uploaded_file)
                if uploaded_file.name.endswith(".csv")
                else pd.read_excel(uploaded_file)
            )
            st.success(f"File '{uploaded_file.name}' berhasil dimuat!")

if df_raw is None:
    st.info("👈 Silakan unggah file CSV/Excel Anda di panel sebelah kiri, atau pilih **Mode Uji Coba (Data Sampel)**.")
    st.stop()

# Jalankan analisis kebocoran pajak & prediksi
df_hasil = analyze_tax_leakage(df_raw)
df_prediksi = forecast_pad_revenue(df_raw, periods_ahead=horizon_prediksi)

total_target = df_hasil["target_anggaran"].sum()
total_potensi = df_hasil["estimasi_potensi_riil"].sum()
total_realisasi = df_hasil["realisasi_setoran"].sum()
total_tax_gap = df_hasil["Tax_Gap_Rp"].sum()
capaian_persen = (total_realisasi / total_target * 100) if total_target > 0 else 0.0
jml_risiko_tinggi = (df_hasil["Tingkat_Risiko"].str.startswith("TINGGI")).sum()

# --- METRIK UTAMA ---
m1, m2, m3, m4 = st.columns(4)
m1.metric("Realisasi Penerimaan PAD", f"Rp {total_realisasi:,.0f}", f"{capaian_persen:.1f}% dari Target")
m2.metric("Estimasi Potensi Riil", f"Rp {total_potensi:,.0f}", f"Target Rp {total_target:,.0f}")
m3.metric(
    "Potensi Kebocoran (Tax Gap)",
    f"Rp {total_tax_gap:,.0f}",
    "Perlu Intensifikasi" if total_tax_gap > 0 else "Optimal",
    delta_color="inverse" if total_tax_gap > 0 else "normal"
)
m4.metric(
    "Objek Pajak Risiko Tinggi",
    f"{jml_risiko_tinggi} Pelaporan",
    "Prioritas Pemeriksaan" if jml_risiko_tinggi > 0 else "Aman",
    delta_color="inverse" if jml_risiko_tinggi > 0 else "normal"
)

st.divider()

# --- 4 TAB UTAMA ---
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Monitoring PAD & Tax Gap",
    "🚨 Deteksi Ketidakwajaran WP",
    "📈 Prediksi Pendapatan Pajak",
    "📑 Ekspor Kertas Kerja Audit"
])

# === TAB 1: MONITORING PAD & TAX GAP ===
with tab1:
    sektor_summary = (
        df_hasil.groupby("sektor_pajak", as_index=False)[["target_anggaran", "estimasi_potensi_riil", "realisasi_setoran", "Tax_Gap_Rp"]]
        .sum()
    )

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Perbandingan Target, Potensi & Realisasi per Sektor")
        df_melt = sektor_summary.melt(
            id_vars="sektor_pajak",
            value_vars=["target_anggaran", "estimasi_potensi_riil", "realisasi_setoran"],
            var_name="Kategori",
            value_name="Nominal_Rp"
        )
        fig_bar = px.bar(
            df_melt,
            x="sektor_pajak",
            y="Nominal_Rp",
            color="Kategori",
            barmode="group",
            color_discrete_sequence=["#94A3B8", "#2563EB", "#10B981"]
        )
        fig_bar.update_layout(xaxis_title="Sektor Pajak", yaxis_title="Nominal (Rp)", margin=dict(t=20, b=20, l=10, r=10))
        st.plotly_chart(fig_bar, use_container_width=True)

    with c2:
        st.subheader("Proporsi Kebocoran Pajak (Tax Gap) per Sektor")
        if sektor_summary["Tax_Gap_Rp"].sum() > 0:
            fig_pie = px.pie(
                sektor_summary,
                names="sektor_pajak",
                values="Tax_Gap_Rp",
                hole=0.45,
                color_discrete_sequence=px.colors.sequential.Reds_r
            )
            fig_pie.update_layout(margin=dict(t=20, b=20, l=10, r=10))
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.success("Tidak ditemukan selisih Tax Gap pada sektor pajak daerah.")

    st.subheader("Rekapitulasi Kinerja per Sektor Pajak")
    st.dataframe(sektor_summary, use_container_width=True, hide_index=True)

# === TAB 2: DETEKSI KETIDAKWAJARAN WAJIB PAJAK ===
with tab2:
    st.subheader("Hasil Deteksi Anomali Pelaporan (Isolation Forest & Z-Score)")
    pilih_risiko = st.multiselect(
        "Filter Tingkat Risiko:",
        options=df_hasil["Tingkat_Risiko"].unique().tolist(),
        default=df_hasil["Tingkat_Risiko"].unique().tolist()
    )

    df_wp_filtered = df_hasil[df_hasil["Tingkat_Risiko"].isin(pilih_risiko)].sort_values(by="Tax_Gap_Rp", ascending=False)
    st.dataframe(
        df_wp_filtered[[
            "npwpd", "nama_wajib_pajak", "sektor_pajak", "bulan",
            "estimasi_potensi_riil", "realisasi_setoran", "Tax_Gap_Rp",
            "Rasio_Kepatuhan_%", "Tingkat_Risiko", "Rekomendasi_Audit"
        ]],
        use_container_width=True,
        hide_index=True
    )

# === TAB 3: PREDIKSI PENDAPATAN PAJAK ===
with tab3:
    st.subheader(f"Proyeksi Tren Penerimaan Pajak ({horizon_prediksi} Bulan ke Depan)")
    fig_line = px.line(
        df_prediksi,
        x="bulan",
        y=["realisasi_setoran", "estimasi_potensi_riil", "target_anggaran"],
        markers=True,
        color_discrete_map={
            "realisasi_setoran": "#10B981",
            "estimasi_potensi_riil": "#2563EB",
            "target_anggaran": "#F59E0B"
        }
    )
    fig_line.update_layout(xaxis_title="Periode Bulan", yaxis_title="Nominal (Rp)", margin=dict(t=20, b=20, l=10, r=10))
    st.plotly_chart(fig_line, use_container_width=True)

    st.dataframe(
        df_prediksi[["bulan", "Jenis_Data", "target_anggaran", "estimasi_potensi_riil", "realisasi_setoran"]],
        use_container_width=True,
        hide_index=True
    )

# === TAB 4: EKSPOR KERTAS KERJA AUDIT ===
with tab4:
    st.subheader("Unduh Kertas Kerja Audit Potensi Kebocoran Pajak (.xlsx)")
    st.write(
        "File Excel berisi 3 lembar kerja: **Audit_Wajib_Pajak** (skor risiko & Tax Gap), "
        "**Prioritas_Pemeriksaan** (khusus objek risiko tinggi/sedang), dan **Prediksi_PAD**."
    )

    df_prioritas = df_hasil[df_hasil["Tingkat_Risiko"] != "RENDAH (Wajar)"].sort_values(by="Tax_Gap_Rp", ascending=False)

    buffer_excel = io.BytesIO()
    with pd.ExcelWriter(buffer_excel, engine="openpyxl") as writer:
        df_hasil.to_excel(writer, sheet_name="Audit_Wajib_Pajak", index=False)
        df_prioritas.to_excel(writer, sheet_name="Prioritas_Pemeriksaan", index=False)
        df_prediksi.to_excel(writer, sheet_name="Prediksi_PAD", index=False)

    st.download_button(
        label="📥 Unduh Kertas Kerja TAXLEAK INTELLIGENCE (.xlsx)",
        data=buffer_excel.getvalue(),
        file_name="Kertas_Kerja_TaxLeak_Intelligence.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
