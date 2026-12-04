import streamlit as st
import base64
import pandas as pd
from pathlib import Path
from PIL import Image, ImageOps
from io import BytesIO
import requests
from datetime import datetime
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.pipeline import Pipeline

st.set_page_config(page_title="NegoroKepri", page_icon="🌊", layout="wide")

# ---------- KONFIGURASI ----------
LATITUDE = 0.9186
LONGITUDE = 104.4665
DATA_FILE = Path(__file__).parent / "data_wisata.csv"

# Gambar ilustrasi destinasi (dapat diganti dengan foto dokumentasi kelompok).
DESTINATION_IMAGES = {
    "Pantai Tanjung Siambang":
        "https://images.unsplash.com/photo-1507525428034-b723cf961d3e?w=1200",

    "Pulau Terkulai":
        "https://images.unsplash.com/photo-1506953823976-52e1fdc0149a?w=1200",

    "Pulau Sekatap":
        "https://images.unsplash.com/photo-1519046904884-53103b34b206?w=1200",

    "Pulau Los":
        "https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=1200",

    "Pantai Kelam Pagi":
        "https://images.unsplash.com/photo-1473116763249-2faaef81ccda?w=1200",
}


# ---------- TAMPILAN ----------
st.markdown("""
<style>
/* Menyamakan ukuran seluruh gambar destinasi */
div[data-testid="stImage"] img {
    width: 100% !important;
    height: 220px !important;
    object-fit: cover !important;
    border-radius: 12px !important;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
/* Memperjelas tulisan pada kartu informasi */
[data-testid="stMetricLabel"] {
    color: #52656b !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: #123b40 !important;
    font-weight: 700 !important;
}

[data-testid="stMetricDelta"] {
    color: #247a65 !important;
}

/* Memperjelas teks utama */
.main p,
.main span,
.main label {
    color: #263f43;
}
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #f5f8f7; color: #17383a; }
[data-testid="stSidebar"] { background: #103d40; }
[data-testid="stSidebar"] * { color: #f4ffff !important; }
[data-testid="stSidebar"] [data-baseweb="select"] * { color: #17383a !important; }
.hero {
  padding: 2.2rem 2.4rem; border-radius: 24px; color: white;
  background: linear-gradient(115deg, rgba(7,53,58,.96), rgba(12,111,111,.72)),
  url('https://images.unsplash.com/photo-1500375592092-40eb2168fd21?w=1600') center/cover;
  margin-bottom: 1.5rem;
}

/* Susunan banner: tulisan di kiri, logo di ruang kosong sebelah kanan */
.hero-content {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 2rem;
}

.hero-copy {
    flex: 1;
    min-width: 0;
}

.hero-logo {
    width: 190px;
    height: 190px;
    object-fit: contain;
    flex: 0 0 auto;
}

@media (max-width: 700px) {
    .hero-content {
        flex-direction: column;
        align-items: flex-start;
    }

    .hero-logo {
        width: 120px;
        height: 120px;
    }
}

.hero h1 { color: white; font-size: clamp(2.2rem, 5vw, 3.8rem); margin: 0; }
.hero p { color: #e2f5f1; font-size: 1.05rem; max-width: 680px; }
.eyebrow { text-transform: uppercase; letter-spacing: .16em; font-size: .72rem; font-weight: 700; color: #a8e2d6; }
.section-kicker { color: #168078; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; font-size: .75rem; }
.destination-card {
  background: white; border: 1px solid #e0eae7; border-radius: 18px;
  padding: 1rem; margin-bottom: .8rem; box-shadow: 0 5px 18px rgba(18,65,61,.05);
}
.small-muted { color: #64807c; font-size: .88rem; }
div[data-testid="stMetric"] {
  background: white; border: 1px solid #e0eae7; padding: 1rem 1.1rem;
  border-radius: 16px; box-shadow: 0 4px 14px rgba(18,65,61,.04);
}
div.stButton > button { border-radius: 12px; font-weight: 700; }
footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ---------- DATA & API ----------
def resize_destination_image(image_source):
    try:
        if image_source.startswith("http"):
            response = requests.get(image_source, timeout=10)
            response.raise_for_status()
            image = Image.open(BytesIO(response.content))
        else:
            image = Image.open(image_source)

        image = image.convert("RGB")

        image = ImageOps.fit(
            image,
            (900, 506),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5)
        )

        return image

    except Exception:
        return None
    
@st.cache_data
def load_destinations():
    df = pd.read_csv(DATA_FILE)
    required = {"nama", "jenis", "lokasi", "minat", "aktivitas", "akses", "catatan", "status_verifikasi"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Kolom CSV belum lengkap: {', '.join(sorted(missing))}")
    return df

@st.cache_data(ttl=900)
def get_weather():
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": LATITUDE, "longitude": LONGITUDE,
            "current": "temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m",
            "daily": "precipitation_sum,wind_speed_10m_max",
            "timezone": "Asia/Jakarta", "forecast_days": 1,
        }, timeout=20
    )
    response.raise_for_status()
    return response.json()

@st.cache_data(ttl=900)
def get_marine():
    response = requests.get(
        "https://marine-api.open-meteo.com/v1/marine",
        params={
            "latitude": LATITUDE, "longitude": LONGITUDE,
            "current": "wave_height,wave_period", "timezone": "Asia/Jakarta",
        }, timeout=20
    )
    response.raise_for_status()
    return response.json()

def weather_label(code):
    if code == 0: return "Cerah"
    if code in [1, 2, 3]: return "Berawan"
    if code in [45, 48]: return "Kabut"
    if code in [51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82]: return "Hujan"
    if code in [71, 73, 75, 77, 85, 86]: return "Salju"
    if code in [95, 96, 99]: return "Badai petir"
    return "Tidak diketahui"

def apply_rules(weather, marine):
    current, daily = weather["current"], weather["daily"]
    sea = marine.get("current", {})
    code = int(current.get("weather_code", -1))
    rain = float(daily.get("precipitation_sum", [current.get("precipitation", 0)])[0])
    wind = float(daily.get("wind_speed_10m_max", [current.get("wind_speed_10m", 0)])[0])
    wave_value = sea.get("wave_height")
    wave = float(wave_value) if wave_value is not None else None
    label = weather_label(code)
    warnings = []
    # Ambang berikut adalah parameter prototipe, bukan standar keselamatan resmi.
    if label in ["Hujan", "Badai petir"]:
        warnings.append(f"Kondisi cuaca terindikasi {label.lower()}.")
    if rain >= 5:
        warnings.append(f"Prakiraan hujan harian sekitar {rain:.1f} mm.")
    if wind >= 30:
        warnings.append(f"Kecepatan angin maksimum diprakirakan {wind:.1f} km/jam.")
    if wave is None:
        warnings.append("Data gelombang tidak tersedia; jangan menganggap kondisi laut aman.")
    elif wave >= 1.25:
        warnings.append(f"Tinggi gelombang model sekitar {wave:.2f} m.")
    return {
        "cuaca": label, "hujan_mm": rain, "angin_kmh": wind,
        "gelombang_m": wave, "peringatan": warnings, "risiko": bool(warnings),
    }

def make_training_data():
    # Dataset simulasi untuk demonstrasi metode, bukan data observasi lapangan.
    rows = [
        ["Cerah", 0.0, 10, 0.4, "Pantai", "Santai", "Bahari"],
        ["Cerah", 0.0, 15, 0.6, "Pulau", "Snorkeling", "Bahari"],
        ["Berawan", 1.0, 18, 0.8, "Pantai", "Fotografi", "Bahari"],
        ["Berawan", 2.0, 20, 0.9, "Pulau", "Santai", "Bahari"],
        ["Hujan", 8.0, 25, 1.4, "Pantai", "Kuliner", "Alternatif darat"],
        ["Hujan", 12.0, 32, 1.8, "Pulau", "Snorkeling", "Tidak disarankan"],
        ["Badai petir", 15.0, 40, 2.2, "Pulau", "Santai", "Tidak disarankan"],
        ["Cerah", 0.0, 12, 0.5, "Pantai", "Kuliner", "Bahari"],
        ["Berawan", 3.0, 22, 1.0, "Pulau", "Snorkeling", "Bahari"],
        ["Hujan", 6.0, 31, 1.3, "Pulau", "Fotografi", "Alternatif darat"],
        ["Cerah", 0.0, 8, 0.3, "Pulau", "Fotografi", "Bahari"],
        ["Badai petir", 18.0, 45, 2.5, "Pantai", "Snorkeling", "Tidak disarankan"],
        ["Berawan", 0.5, 16, 0.7, "Pantai", "Santai", "Bahari"],
        ["Hujan", 10.0, 28, 1.6, "Pantai", "Fotografi", "Alternatif darat"],
        ["Cerah", 0.0, 17, 0.9, "Pulau", "Santai", "Bahari"],
        ["Berawan", 2.0, 24, 1.2, "Pulau", "Snorkeling", "Alternatif darat"],
    ]
    return pd.DataFrame(rows, columns=[
        "cuaca", "hujan_mm", "angin_kmh", "gelombang_m",
        "jenis", "minat", "label_rekomendasi"
    ])

def build_model():
    train = make_training_data()
    categorical = ["cuaca", "jenis", "minat"]
    numeric = ["hujan_mm", "angin_kmh", "gelombang_m"]
    preprocess = ColumnTransformer([
        ("kategori", OneHotEncoder(handle_unknown="ignore"), categorical),
        ("angka", "passthrough", numeric),
    ])
    model = Pipeline([
        ("preprocess", preprocess),
        ("tree", DecisionTreeClassifier(max_depth=4, random_state=42)),
    ])
    model.fit(train[categorical + numeric], train["label_rekomendasi"])
    return model, train

def get_conditions():
    try:
        weather = get_weather()
        marine = get_marine()
        return weather, marine, apply_rules(weather, marine), None
    except Exception as exc:
        return None, None, None, str(exc)

def filter_destinations(df, interest, kind):
    result = df.copy()
    if kind != "Semua":
        result = result[result["jenis"].str.lower() == kind.lower()]
    return result[result["minat"].str.contains(interest, case=False, na=False)]


# ---------- KARTU DESTINASI WISATA ----------
def show_destination_cards(df):

    if df.empty:
        st.info(
            "Belum ada destinasi yang cocok dengan kombinasi filter ini. "
            "Coba ubah minat atau jenis destinasi."
        )
        return

    # Membuat tiga kolom dengan lebar yang sama
    cols = st.columns(3, gap="large")

    for index, (_, item) in enumerate(df.iterrows()):

        with cols[index % 3]:

            # Mengambil gambar berdasarkan nama destinasi
            image_url = DESTINATION_IMAGES.get(
                item["nama"],
                DESTINATION_IMAGES["Pantai Tanjung Siambang"]
            )

            # Menyamakan rasio gambar menjadi 16:9
            image = resize_destination_image(image_url)

            if image is not None:
                st.image(
                    image,
                    use_container_width=True
                )
            else:
                st.warning("Gambar destinasi tidak tersedia.")

            # Nama destinasi
            st.markdown(f"**{item['nama']}**")

            # Jenis dan lokasi
            st.caption(
                f"{item['jenis']} · {item['lokasi']}"
            )

            # Aktivitas wisata
            st.write(item["aktivitas"])

            # Detail dan akses
            with st.expander("Detail dan akses"):

                st.write(f"**Akses:** {item['akses']}")

                st.write(f"**Catatan:** {item['catatan']}")

                st.caption(
                    f"Status data: {item['status_verifikasi']}"
                )

# ---------- SIDEBAR NAVIGASI ----------
try:
    destinations = load_destinations()
except Exception as exc:
    st.error(f"Gagal membaca database wisata: {exc}")
    st.stop()

with st.sidebar:
    BASE_DIR = Path(__file__).resolve().parent

    st.image(str(BASE_DIR / "assets" / "logo.png"), width=150)

    st.markdown("## NegoroKepri")
    st.caption("Jelajahi wisata bahari Kepulauan Riau")
    page = st.radio(
        "MENU UTAMA",
        ["Beranda", "Wisata Bahari", "Cuaca Terkini", "Rekomendasi AI", "Tentang Aplikasi"],
        label_visibility="visible",
    )
    st.divider()
    st.caption("Prototype akademik · Tanjungpinang")

# ---------- HALAMAN BERANDA ----------
if page == "Beranda":
    # Membaca logo dari folder assets
    logo_path = Path(__file__).parent / "assets" / "logo.png"

    if logo_path.exists():
        logo_base64 = base64.b64encode(logo_path.read_bytes()).decode("utf-8")
        logo_html = (
            f'<img src="data:image/png;base64,{logo_base64}" '
            'class="hero-logo" alt="Logo NegoroKepri">'
        )
    else:
        logo_html = ""
        st.warning("Logo tidak ditemukan. Pastikan file tersedia di assets/logo.png.")

    # Banner utama dengan logo di ruang kosong sebelah kanan
    st.markdown(f"""
    <div class="hero">
        <div class="hero-content">
            <div class="hero-copy">
                <div class="eyebrow">Pesona bahari Kepulauan Riau</div>
                <h1>Jelajahi Keindahan<br>NegoroKepri</h1>
                <p>Temukan inspirasi pantai dan pulau, pantau prakiraan cuaca, dan lihat rekomendasi berbasis AI sebelum merencanakan perjalanan.</p>
            </div>
            {logo_html}
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-kicker">Mulai penjelajahan</div>', unsafe_allow_html=True)
    st.title("Wisata bahari, lebih terencana.")
    a, b, c = st.columns(3)
    with a:
        st.markdown("### 🏝️ Wisata Bahari")
        st.write("Jelajahi daftar destinasi pantai dan pulau di Tanjungpinang.")
    with b:
        st.markdown("### 🌤️ Cuaca Terkini")
        st.write("Lihat prakiraan cuaca dan informasi kondisi laut dari API.")
    with c:
        st.markdown("### 🤖 Rekomendasi AI")
        st.write("Gunakan preferensi wisata dan prototipe Decision Tree.")
    st.divider()
    st.subheader("Destinasi pilihan")
    show_destination_cards(destinations.head(3))
    st.caption("Informasi destinasi pada prototipe ini masih memerlukan verifikasi lapangan.")

# ---------- HALAMAN WISATA ----------
elif page == "Wisata Bahari":
    st.markdown('<div class="section-kicker">Jelajahi destinasi</div>', unsafe_allow_html=True)
    st.title("Wisata Bahari Tanjungpinang")
    st.write("Pilih kategori untuk melihat daftar destinasi yang tersedia pada database prototipe.")
    kind = st.selectbox("Kategori destinasi", ["Semua", "Pantai", "Pulau"], key="wisata_kind")
    show_destination_cards(destinations if kind == "Semua" else destinations[destinations["jenis"].str.lower() == kind.lower()])
    st.info("Akses, fasilitas, izin kunjungan, dan kondisi operasional perlu dikonfirmasi kepada pengelola atau operator setempat.")

# ---------- HALAMAN CUACA ----------
elif page == "Cuaca Terkini":
    st.markdown('<div class="section-kicker">Informasi lingkungan</div>', unsafe_allow_html=True)
    st.title("Cuaca dan Kondisi Laut")
    st.write("Prakiraan umum menggunakan koordinat pusat Kota Tanjungpinang.")
    with st.spinner("Mengambil data prakiraan..."):
        weather_data, marine_data, conditions, error = get_conditions()
    if error:
        st.error("Data cuaca atau gelombang belum berhasil diambil dari layanan API.")
        st.caption(f"Detail teknis: {error}")
        st.info("Periksa koneksi internet, lalu muat ulang aplikasi.")
    else:
        current = weather_data["current"]
        x1, x2, x3, x4 = st.columns(4)
        x1.metric("Kondisi", conditions["cuaca"])
        x2.metric("Suhu saat ini", f'{current.get("temperature_2m", "—")} °C')
        x3.metric("Angin maksimum", f'{conditions["angin_kmh"]:.1f} km/jam')
        x4.metric("Tinggi gelombang model", f'{conditions["gelombang_m"]:.2f} m' if conditions["gelombang_m"] is not None else "Tidak tersedia")
        st.metric("Prakiraan hujan harian", f'{conditions["hujan_mm"]:.1f} mm')
        if conditions["peringatan"]:
            for warning in conditions["peringatan"]:
                st.warning(warning)
        else:
            st.success("Tidak ada pemicu peringatan pada aturan prototipe.")
        st.caption(f"Terakhir dimuat: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')} (waktu perangkat)")
    st.warning("Data berasal dari model prakiraan pada koordinat pusat Tanjungpinang, bukan pengukuran langsung di setiap pantai/pulau. Periksa informasi BMKG dan konfirmasi kepada operator setempat.")


# ---------- HALAMAN REKOMENDASI AI ----------
elif page == "Rekomendasi AI":
    st.markdown('<div class="section-kicker">SMART DESTINATION FINDER</div>', unsafe_allow_html=True)
    st.title("Rekomendasi Wisata Berbasis AI")
    st.write(
        "Temukan destinasi wisata yang sesuai dengan minatmu "
        "berdasarkan preferensi dan analisis kondisi cuaca serta laut."
    )

    st.markdown("### 1. Atur preferensi wisata")
    p1, p2 = st.columns(2)

    with p1:
        selected_interest = st.selectbox(
            "Minat wisata",
            ["Santai", "Fotografi", "Snorkeling", "Kuliner"],
            key="ai_interest"
        )

    with p2:
        selected_type = st.selectbox(
            "Jenis destinasi",
            ["Semua", "Pantai", "Pulau"],
            key="ai_type"
        )

    filtered = filter_destinations(
        destinations,
        selected_interest,
        selected_type
    )

    st.divider()
    st.markdown("### 2. Analisis kondisi dan rekomendasi")

    with st.spinner("AI sedang menganalisis data..."):
        weather_data, marine_data, conditions, error = get_conditions()

    model, training_data = build_model()

    if error:
        st.error(
            "Data cuaca atau gelombang belum tersedia. "
            "Klasifikasi kondisi terkini tidak dapat dilakukan."
        )
        st.caption(f"Detail teknis: {error}")
        st.info("Berikut destinasi berdasarkan preferensi yang dipilih.")
        show_destination_cards(filtered)

    else:
        current_type = (
            selected_type
            if selected_type != "Semua"
            else (
                filtered.iloc[0]["jenis"]
                if not filtered.empty
                else "Pantai"
            )
        )

        input_row = pd.DataFrame([{
            "cuaca": conditions["cuaca"],
            "hujan_mm": conditions["hujan_mm"],
            "angin_kmh": conditions["angin_kmh"],
            "gelombang_m": (
                conditions["gelombang_m"]
                if conditions["gelombang_m"] is not None
                else 99
            ),
            "jenis": current_type,
            "minat": selected_interest,
        }])

        prediction = model.predict(input_row)[0]

        st.markdown("#### Hasil analisis Decision Tree")

        result_col, info_col = st.columns([1, 2])

        with result_col:
            st.metric("Hasil klasifikasi", prediction)

        with info_col:
            if conditions["risiko"] or prediction == "Tidak disarankan":
                st.error(
                    "Terdapat sinyal risiko pada data prakiraan atau "
                    "hasil model. Pertimbangkan menunda aktivitas laut terbuka."
                )
            elif prediction == "Alternatif darat":
                st.warning(
                    "Model menyarankan mempertimbangkan kegiatan "
                    "alternatif di darat atau pesisir."
                )
            else:
                st.success(
                    "Tidak ada pemicu peringatan pada aturan prototipe. "
                    "Hasil ini bukan konfirmasi bahwa lokasi aman."
                )

        st.divider()
        st.markdown("### 3. Kondisi cuaca dan laut")

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            st.metric("Kondisi cuaca", str(conditions["cuaca"]))

        with c2:
            st.metric("Curah hujan", f'{conditions["hujan_mm"]} mm')

        with c3:
            st.metric("Kecepatan angin", f'{conditions["angin_kmh"]} km/jam')

        with c4:
            wave = conditions["gelombang_m"]
            st.metric(
                "Tinggi gelombang",
                f"{wave} m" if wave is not None else "Tidak tersedia"
            )

        st.divider()
        st.markdown("### 4. Destinasi yang sesuai preferensi")

        if filtered.empty:
            st.info(
                "Belum ada destinasi yang cocok dengan kombinasi "
                "preferensi ini. Silakan ubah minat atau jenis destinasi."
            )
        else:
            st.success(
                f"Ditemukan {len(filtered)} destinasi yang sesuai "
                "dengan preferensimu."
            )
            show_destination_cards(filtered)

    st.caption(
        "Catatan: Decision Tree menggunakan data latihan simulasi. "
        "Aturan dan hasil klasifikasi merupakan prototipe akademik, "
        "bukan standar keselamatan resmi. Data cuaca dan laut menggunakan "
        "koordinat pusat Tanjungpinang."
    )

    with st.expander("Lihat struktur pohon keputusan"):
        feature_names = model.named_steps["preprocess"].get_feature_names_out()
        st.code(
            export_text(
                model.named_steps["tree"],
                feature_names=list(feature_names)
            ),
            language="text"
        )

    with st.expander("Lihat data latihan simulasi"):
        st.dataframe(
            training_data,
            use_container_width=True,
            hide_index=True
        )


# ---------- HALAMAN TENTANG APLIKASI ----------
elif page == "Tentang Aplikasi":

    st.title("🌊 Tentang NegoroKepri")
    st.markdown("""
    <div class="hero">
        <div class="eyebrow">Mengenal NegoroKepri</div>
        <h1>Jelajahi Pesona Bahari<br>Kepulauan Riau</h1>
        <p>
        NegoroKepri merupakan aplikasi informasi wisata bahari
        yang dirancang untuk membantu pengguna mengenal destinasi
        wisata pantai dan pulau di Kepulauan Riau.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("🎯 Tujuan Aplikasi")
    st.write("""
    Aplikasi ini dikembangkan sebagai prototype akademik
    untuk memberikan kemudahan dalam memperoleh informasi
    destinasi wisata bahari, kondisi cuaca, serta rekomendasi
    wisata berdasarkan preferensi pengguna.
    """)

    st.subheader("✨ Fitur Utama")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 🏝️ Informasi Wisata")
        st.write("Menampilkan informasi destinasi pantai dan pulau.")

        st.markdown("### 🌤️ Informasi Cuaca")
        st.write("Menyediakan informasi cuaca untuk membantu perencanaan wisata.")

    with col2:
        st.markdown("### 🤖 Rekomendasi AI")
        st.write("Memberikan rekomendasi wisata menggunakan pendekatan Decision Tree.")

        st.markdown("### 🗺️ Eksplorasi Destinasi")
        st.write("Membantu pengguna mengenal potensi wisata bahari Kepulauan Riau.")

    st.divider()

    st.subheader("📍 Wilayah Pengembangan")
    st.write("""
    Fokus pengembangan prototype ini adalah wilayah
    Tanjungpinang dan potensi wisata bahari Kepulauan Riau.
    """)

    st.divider()

    st.subheader("👨‍💻 Informasi Pengembang")

    st.write("**Nama Pengembang:** Kelompok 9")
    st.write("**Nama Aplikasi:** NegoroKepri")
    st.write("**Kategori:** Prototype Aplikasi Wisata Bahari")
    st.write("**Lokasi Pengembangan:** Tanjungpinang, Kepulauan Riau")
    st.write("**Tujuan:** Pengembangan Prototype Akademik")

