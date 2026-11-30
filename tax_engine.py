import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression


def get_sample_pad_datasets() -> dict[str, pd.DataFrame]:
    """Menyediakan 2 skenario dataset sampel pajak daerah siap pakai & siap unduh."""
    cols = [
        "npwpd", "nama_wajib_pajak", "sektor_pajak", "kecamatan",
        "bulan", "target_anggaran", "estimasi_potensi_riil",
        "realisasi_setoran", "indikator_operasional"
    ]

    # Skenario A: Ditemukan Indikasi Kebocoran (Under-reporting) & Anomali Setoran
    data_kebocoran = [
        ["NPWPD-001", "Hotel Grand Melati", "Pajak Hotel", "Bengkalis", "2026-01", 80000000, 85000000, 82000000, "Okupansi 78% (60 kamar)"],
        ["NPWPD-001", "Hotel Grand Melati", "Pajak Hotel", "Bengkalis", "2026-02", 80000000, 88000000, 85000000, "Okupansi 81% (60 kamar)"],
        ["NPWPD-001", "Hotel Grand Melati", "Pajak Hotel", "Bengkalis", "2026-03", 85000000, 92000000, 31000000, "Okupansi 84% namun setoran anjlok 63%"],
        ["NPWPD-002", "Restoran Laut Biru", "Pajak Restoran", "Bantan", "2026-01", 45000000, 50000000, 48000000, "Rata-rata 140 transaksi/hari"],
        ["NPWPD-002", "Restoran Laut Biru", "Pajak Restoran", "Bantan", "2026-02", 45000000, 52000000, 49000000, "Rata-rata 145 transaksi/hari"],
        ["NPWPD-002", "Restoran Laut Biru", "Pajak Restoran", "Bantan", "2026-03", 50000000, 55000000, 18000000, "Parkir penuh tapi laporan omzet turun drastis"],
        ["NPWPD-003", "Karaoke Bintang Malam", "Pajak Hiburan", "Mandau", "2026-01", 60000000, 75000000, 35000000, "15 ruang VIP aktif setiap malam"],
        ["NPWPD-003", "Karaoke Bintang Malam", "Pajak Hiburan", "Mandau", "2026-02", 60000000, 78000000, 34000000, "15 ruang VIP aktif setiap malam"],
        ["NPWPD-003", "Karaoke Bintang Malam", "Pajak Hiburan", "Mandau", "2026-03", 65000000, 80000000, 32000000, "Selisih potensi konsisten >50%"],
        ["NPWPD-004", "PT Media Reklame Jaya", "Pajak Reklame", "Mandau", "2026-01", 30000000, 30000000, 30000000, "12 titik billboard terpasang"],
        ["NPWPD-004", "PT Media Reklame Jaya", "Pajak Reklame", "Mandau", "2026-02", 30000000, 30000000, 29500000, "12 titik billboard terpasang"],
        ["NPWPD-004", "PT Media Reklame Jaya", "Pajak Reklame", "Mandau", "2026-03", 32000000, 32000000, 31500000, "Sesuai kontrak izin reklame"],
        ["NPWPD-005", "Plaza Parkir Sentral", "Pajak Parkir", "Bukit Batu", "2026-01", 25000000, 28000000, 26000000, "Kapasitas 200 kendaraan/hari"],
        ["NPWPD-005", "Plaza Parkir Sentral", "Pajak Parkir", "Bukit Batu", "2026-02", 25000000, 29000000, 27000000, "Kapasitas 210 kendaraan/hari"],
        ["NPWPD-005", "Plaza Parkir Sentral", "Pajak Parkir", "Bukit Batu", "2026-03", 28000000, 32000000, 11000000, "Gate parkir manual tanpa struk elektronik"],
        ["NPWPD-006", "Kopi Nusantara Space", "Pajak Restoran", "Bengkalis", "2026-01", 20000000, 21000000, 20500000, "Tapping box aktif dan sinkron"],
        ["NPWPD-006", "Kopi Nusantara Space", "Pajak Restoran", "Bengkalis", "2026-02", 20000000, 22000000, 21800000, "Tapping box aktif dan sinkron"],
        ["NPWPD-006", "Kopi Nusantara Space", "Pajak Restoran", "Bengkalis", "2026-03", 22000000, 23000000, 22800000, "Tapping box aktif dan sinkron"],
    ]

    # Skenario B: Realisasi Stabil & Kepatuhan Tinggi
    data_patuh = [
        ["NPWPD-101", "Hotel Sahid Raya", "Pajak Hotel", "Bengkalis", "2026-01", 70000000, 72000000, 71500000, "Tapping box online 100%"],
        ["NPWPD-101", "Hotel Sahid Raya", "Pajak Hotel", "Bengkalis", "2026-02", 70000000, 74000000, 73800000, "Tapping box online 100%"],
        ["NPWPD-101", "Hotel Sahid Raya", "Pajak Hotel", "Bengkalis", "2026-03", 75000000, 78000000, 77500000, "Tapping box online 100%"],
        ["NPWPD-102", "RM Sederhana Indah", "Pajak Restoran", "Mandau", "2026-01", 35000000, 36000000, 35500000, "Pelaporan e-SPTPD tepat waktu"],
        ["NPWPD-102", "RM Sederhana Indah", "Pajak Restoran", "Mandau", "2026-02", 35000000, 37000000, 36800000, "Pelaporan e-SPTPD tepat waktu"],
        ["NPWPD-102", "RM Sederhana Indah", "Pajak Restoran", "Mandau", "2026-03", 38000000, 39000000, 38900000, "Pelaporan e-SPTPD tepat waktu"],
        ["NPWPD-103", "CV Reklame Mandiri", "Pajak Reklame", "Bantan", "2026-01", 25000000, 25000000, 25000000, "Sesuai SKPD"],
        ["NPWPD-103", "CV Reklame Mandiri", "Pajak Reklame", "Bantan", "2026-02", 25000000, 25000000, 25000000, "Sesuai SKPD"],
        ["NPWPD-103", "CV Reklame Mandiri", "Pajak Reklame", "Bantan", "2026-03", 25000000, 25000000, 25000000, "Sesuai SKPD"],
    ]

    return {
        "Skenario A: Indikasi Kebocoran & Anomali Setoran (Default)": pd.DataFrame(data_kebocoran, columns=cols),
        "Skenario B: Realisasi Optimal & Patuh Anggaran": pd.DataFrame(data_patuh, columns=cols),
    }


def analyze_tax_leakage(df: pd.DataFrame) -> pd.DataFrame:
    """Menghitung Tax Gap dan menjalankan deteksi ketidakwajaran (Isolation Forest + Z-Score)."""
    data = df.copy()
    for col in ["target_anggaran", "estimasi_potensi_riil", "realisasi_setoran"]:
        data[col] = pd.to_numeric(data[col], errors="coerce").fillna(0)

    # 1. Hitung Tax Gap (Potensi Riil - Realisasi Setoran)
    data["Tax_Gap_Rp"] = (data["estimasi_potensi_riil"] - data["realisasi_setoran"]).clip(lower=0)
    data["Rasio_Kepatuhan_%"] = np.where(
        data["estimasi_potensi_riil"] > 0,
        (data["realisasi_setoran"] / data["estimasi_potensi_riil"]) * 100,
        100.0
    ).round(1)

    # 2. Hitung Z-Score dari Rasio Kepatuhan
    mean_rasio = data["Rasio_Kepatuhan_%"].mean()
    std_rasio = data["Rasio_Kepatuhan_%"].std()
    if std_rasio and std_rasio > 0:
        data["Z_Score"] = ((data["Rasio_Kepatuhan_%"] - mean_rasio) / std_rasio).round(2)
    else:
        data["Z_Score"] = 0.0

    # 3. Deteksi Anomali Multivariat dengan Isolation Forest
    features = data[["estimasi_potensi_riil", "realisasi_setoran", "Tax_Gap_Rp", "Rasio_Kepatuhan_%"]]
    if len(data) >= 5:
        iso = IsolationForest(contamination=0.2, random_state=42)
        preds = iso.fit_predict(features)
        data["Flag_ML"] = np.where(preds == -1, "Anomali", "Normal")
    else:
        data["Flag_ML"] = np.where(data["Rasio_Kepatuhan_%"] < 75, "Anomali", "Normal")

    # 4. Penentuan Tingkat Risiko & Rekomendasi Pemeriksaan
    risiko_list = []
    rekom_list = []

    for _, row in data.iterrows():
        rasio = row["Rasio_Kepatuhan_%"]
        gap = row["Tax_Gap_Rp"]
        is_anomali = row["Flag_ML"] == "Anomali"

        if rasio < 65 or (is_anomali and gap >= 15000000):
            risiko_list.append("TINGGI (Indikasi Kebocoran)")
            rekom_list.append(
                f"Prioritas Audit Lapangan & Uji Petik Omzet (Potensi selisih Rp {gap:,.0f})."
            )
        elif rasio < 85 or is_anomali:
            risiko_list.append("SEDANG (Perlu Klarifikasi)")
            rekom_list.append(
                "Terbitkan Surat Imbauan Klarifikasi SPTPD & cek sinkronisasi Tapping Box."
            )
        else:
            risiko_list.append("RENDAH (Wajar)")
            rekom_list.append("Setoran selaras dengan estimasi kapasitas usaha.")

    data["Tingkat_Risiko"] = risiko_list
    data["Rekomendasi_Audit"] = rekom_list
    return data


def forecast_pad_revenue(df: pd.DataFrame, periods_ahead: int = 3) -> pd.DataFrame:
    """Memprediksi penerimaan PAD untuk beberapa bulan ke depan menggunakan Linear Regression."""
    monthly = (
        df.groupby("bulan", as_index=False)[["target_anggaran", "estimasi_potensi_riil", "realisasi_setoran"]]
        .sum()
        .sort_values("bulan")
        .reset_index(drop=True)
    )

    monthly["Periode_Ke"] = np.arange(1, len(monthly) + 1)
    monthly["Jenis_Data"] = "Historis (Aktual)"

    if len(monthly) < 2:
        return monthly

    X = monthly[["Periode_Ke"]].values
    y_real = monthly["realisasi_setoran"].values
    y_pot = monthly["estimasi_potensi_riil"].values

    model_real = LinearRegression().fit(X, y_real)
    model_pot = LinearRegression().fit(X, y_pot)

    last_period = int(monthly["Periode_Ke"].max())
    last_month_str = str(monthly["bulan"].iloc[-1])

    try:
        base_period = pd.Period(last_month_str, freq="M")
    except Exception:
        base_period = None

    future_rows = []
    for step in range(1, periods_ahead + 1):
        next_idx = last_period + step
        pred_real = max(0.0, float(model_real.predict([[next_idx]])[0]))
        pred_pot = max(pred_real, float(model_pot.predict([[next_idx]])[0]))
        avg_target = float(monthly["target_anggaran"].mean())

        label_bulan = str(base_period + step) if base_period is not None else f"Bulan +{step}"
        future_rows.append({
            "bulan": label_bulan,
            "target_anggaran": avg_target,
            "estimasi_potensi_riil": round(pred_pot, 0),
            "realisasi_setoran": round(pred_real, 0),
            "Periode_Ke": next_idx,
            "Jenis_Data": "Prediksi AI (Proyeksi)"
        })

    df_forecast = pd.concat([monthly, pd.DataFrame(future_rows)], ignore_index=True)
    return df_forecast
