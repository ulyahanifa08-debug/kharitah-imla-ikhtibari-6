import json
import os
import pandas as pd
import requests
import streamlit as st
from google import genai
from google.genai import types

# ==========================================
# KONFIGURASI HALAMAN & GAYA (PASTEL MINT)
# ==========================================
st.set_page_config(
    page_title="خريطة الإملاء — الباب ٦ (الاختباري)",
    page_icon="📝",
    layout="centered",
)

st.markdown(
    """
    <style>
    .stApp { background-color: #f6faf8; }
    .hero-card {
        background: #ffffff;
        border: 1.5px solid #cde7dc;
        border-radius: 14px;
        padding: 18px 22px;
        margin-bottom: 14px;
    }
    .rtl-box {
        direction: rtl;
        text-align: right;
        font-size: 1.25rem;
        line-height: 2.0;
        background-color: #ffffff;
        border: 1.5px solid #b8e0d2;
        border-radius: 12px;
        padding: 16px 20px;
        margin: 10px 0 14px 0;
        color: #1c3831;
    }
    .mcq-card {
        direction: rtl;
        text-align: right;
        background-color: #ffffff;
        border: 1px solid #cde7dc;
        border-radius: 12px;
        padding: 14px 18px;
        margin-bottom: 10px;
        color: #1c3831;
    }
    .stTextArea textarea, .stTextInput input {
        direction: rtl;
        text-align: right;
        font-size: 1.15rem !important;
    }
    .hint-bar {
        background-color: #e8f5ef;
        border-left: 4px solid #3d8b74;
        padding: 10px 14px;
        border-radius: 6px;
        font-size: 0.94rem;
        color: #1c3831;
        margin-bottom: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ==========================================
# BANK TEKS IKHTIBARI (BAB 6)
# ==========================================
TEKS_IKHTIBARI = {
    "المستوى ١ — الكلمات والصيغ (١٠ درجات)": {
        "kode": "bab6_ikhtibari_lvl1",
        "bobot": 10,
        "soal_teks": (
            "اكتب الكلمات التالية بدقة مع مراعاة التاء المربوطة (ة)، والتاء المفتوحة (ت)، والهاء (هـ / ـه):\n"
            "مَدْرَسَةٌ — مَكْتَبَةٌ — حَمْزَةُ — طَلْحَةُ — أُسَامَةُ — قُضَاةٌ — "
            "دُعَاةٌ — عَلَّامَةٌ — بَيْتٌ — مَوْتٌ — نَبَتَ — مِيَاهُهُ"
        ),
        "kunci": (
            "مَدْرَسَةٌ — مَكْتَبَةٌ — حَمْزَةُ — طَلْحَةُ — أُسَامَةُ — قُضَاةٌ — "
            "دُعَاةٌ — عَلَّامَةٌ — بَيْتٌ — مَوْتٌ — نَبَتَ — مِيَاهُهُ"
        ),
        "catatan_penilaian": (
            "Fokus evaluasi Bab 6: membedakan تاء مربوطة (مَدْرَسَةٌ، مَكْتَبَةٌ، حَمْزَةُ، طَلْحَةُ، أُسَامَةُ، قُضَاةٌ، دُعَاةٌ، عَلَّامَةٌ)، "
            "تاء مفتوحة أصلية (بَيْتٌ، مَوْتٌ، نَبَتَ)، dan هاء أصلية + ضمير (مِيَاهُهُ)."
        ),
    },
    "المستوى ٢ — الجمل القصيرة (١٠ درجات)": {
        "kode": "bab6_ikhtibari_lvl2",
        "bobot": 10,
        "soal_teks": (
            "اكتب الجمل التالية مع ضبط أواخر الكلمات المتصلة بالتاء والهاء:\n"
            "1. كَتَبَتْ فَاطِمَةُ رِسَالَةً وَاضِحَةً فِي مَكْتَبَةِ الْجَامِعَةِ.\n"
            "2. كَانَ حَمْزَةُ وَطَلْحَةُ مِنْ أَشْهَرِ قُضَاةِ الْعَدْلِ وَرُوَاةِ الْأَخْبَارِ.\n"
            "3. قَالَ تَعَالَى: ﴿إِنَّ أَوَّلَ بَيْتٍ وُضِعَ لِلنَّاسِ لَلَّذِي بِبَكَّةَ مُبَارَكًا﴾.\n"
            "4. مِيَاهُهُ صَافِيَةٌ، وَمَدْرَسَتُهُ تُحَافِظُ عَلَى نِظَامٍ دَقِيقٍ."
        ),
        "kunci": (
            "1. كَتَبَتْ فَاطِمَةُ رِسَالَةً وَاضِحَةً فِي مَكْتَبَةِ الْجَامِعَةِ.\n"
            "2. كَانَ حَمْزَةُ وَطَلْحَةُ مِنْ أَشْهَرِ قُضَاةِ الْعَدْلِ وَرُوَاةِ الْأَخْبَارِ.\n"
            "3. قَالَ تَعَالَى: ﴿إِنَّ أَوَّلَ بَيْتٍ وُضِعَ لِلنَّاسِ لَلَّذِي بِبَكَّةَ مُبَارَكًا﴾.\n"
            "4. مِيَاهُهُ صَافِيَةٌ، وَمَدْرَسَتُهُ تُحَافِظُ عَلَى نِظَامٍ دَقِيقٍ."
        ),
        "catatan_penilaian": (
            "Fokus evaluasi Bab 6: تاء التأنيث في الفعل (كَتَبَتْ)، تحول التاء المربوطة إلى تاء مفتوحة عند الإضافة/الضمير "
            "(مَكْتَبَةِ، مَدْرَسَتُهُ)، الأسماء المؤنثة لفظًا (حَمْزَةُ، طَلْحَةُ)، جمع التكسير (قُضَاةِ، رُوَاةِ)، والتاء الأصلية (بَيْتٍ)."
        ),
    },
    "المستوى ٣ — الفقرة المتكاملة (٢٠ درجة)": {
        "kode": "bab6_ikhtibari_lvl3",
        "bobot": 20,
        "soal_teks": (
            "اكتب الفقرة التالية كاملة مع الانتباه إلى الفروق الصرفية والإملائية:\n"
            "فِي الْحَيَاةِ الْعِلْمِيَّةِ، لَا يَكْفِي أَنْ يَفْهَمَ الطَّالِبُ مَعْنَى الْكَلِمَةِ فَحَسْبُ، "
            "بَلْ يَحْتَاجُ إِلَى ضَبْطِ رَسْمِهَا حَتَّى لَا يَلْتَبِسَ التَّاءُ الْمَرْبُوطَةُ بِالتَّاءِ الْمَفْتُوحَةِ أَوِ الْهَاءِ. "
            "فَإِذَا تَحَدَّثْتَ عَنْ فَاطِمَةَ وَعَائِشَةَ فَقَدْ تَلْحَظُ تَاءَ التَّأْنِيثِ، "
            "وَإِذَا ذَكَرْتَ حَمْزَةَ وَطَلْحَةَ فَهُوَ مُؤَنَّثٌ لَفْظِيٌّ، "
            "أَمَّا قُضَاةٌ وَرُوَاةٌ فَتَاؤُهُمَا فِي جَمْعِ التَّكْسِيرِ، وَالْعَلَّامَةُ لِلْمُبَالَغَةِ. "
            "وَمَتَى عَرَفْتَ أَصْلَ الْجَذْرِ مِثْلَ بَيْتٍ وَالْمَوْتِ وَنَبَتَ، "
            "وَمَيَّزْتَ بَيْنَ مِيَاهِهِ وَمَدْرَسَتِهِ عِنْدَ اتِّصَالِ الضَّمِيرِ، سَلِمَتْ كِتَابَتُكَ مِنَ الْخَطَأِ."
        ),
        "kunci": (
            "فِي الْحَيَاةِ الْعِلْمِيَّةِ، لَا يَكْفِي أَنْ يَفْهَمَ الطَّالِبُ مَعْنَى الْكَلِمَةِ فَحَسْبُ، "
            "بَلْ يَحْتَاجُ إِلَى ضَبْطِ رَسْمِهَا حَتَّى لَا يَلْتَبِسَ التَّاءُ الْمَرْبُوطَةُ بِالتَّاءِ الْمَفْتُوحَةِ أَوِ الْهَاءِ. "
            "فَإِذَا تَحَدَّثْتَ عَنْ فَاطِمَةَ وَعَائِشَةَ فَقَدْ تَلْحَظُ تَاءَ التَّأْنِيثِ، "
            "وَإِذَا ذَكَرْتَ حَمْزَةَ وَطَلْحَةَ فَهُوَ مُؤَنَّثٌ لَفْظِيٌّ، "
            "أَمَّا قُضَاةٌ وَرُوَاةٌ فَتَاؤُهُمَا فِي جَمْعِ التَّكْسِيرِ، وَالْعَلَّامَةُ لِلْمُبَالَغَةِ. "
            "وَمَتَى عَرَفْتَ أَصْلَ الْجَذْرِ مِثْلَ بَيْتٍ وَالْمَوْتِ وَنَبَتَ، "
            "وَمَيَّزْتَ بَيْنَ مِيَاهِهِ وَمَدْرَسَتِهِ عِنْدَ اتِّصَالِ الضَّمِيرِ، سَلِمَتْ كِتَابَتُكَ مِنَ الْخَطَأِ."
        ),
        "catatan_penilaian": (
            "Fokus evaluasi Bab 6: ketepatan menyeluruh antara تاء التأنيث، هاء التأنيث، التاء المربوطة، والتاء المفتوحة "
            "dalam konteks paragraf akademik."
        ),
    },
}

# ==========================================
# BANK SOAL PILIHAN GANDA JEBAKAN (ة / ت / هـ)
# ==========================================
SOAL_PG_BAB6 = [
    {
        "id": "pg1",
        "pertanyaan": "١. الصيغة الصحيحة لاسم العلم المذكر المختوم بتاء مربوطة (مؤنث لفظي):",
        "opsi": ["طَلْحَةُ", "طَلْحَتُ", "طَلْحَهُ", "طَلْحَةْ"],
        "jawaban": "طَلْحَةُ",
        "penjelasan": "طَلْحَةُ مؤنث لفظي يُرسم بالتاء المربوطة (ة) عند الوقف والوصل.",
    },
    {
        "id": "pg2",
        "pertanyaan": "٢. الكلمة التي تنتهي بتاء مفتوحة أصلية في الجذر هي:",
        "opsi": ["مَدْرَسَةٌ", "بَيْتٌ", "قُضَاةٌ", "مِيَاهُهُ"],
        "jawaban": "بَيْتٌ",
        "penjelasan": "بَيْتٌ تاء أصلية (ب-ي-ت) تبقى مفتوحة وقفًا ووصلًا.",
    },
    {
        "id": "pg3",
        "pertanyaan": "٣. عند إضافة (مَدْرَسَة) إلى ضمير المتكلم المفرد، تُرسم:",
        "opsi": ["مَدْرَسَهِي", "مَدْرَسَتِي", "مَدْرَسَةِي", "مَدْرَسَتْي"],
        "jawaban": "مَدْرَسَتِي",
        "penjelasan": "تتحول التاء المربوطة إلى تاء مفتوحة (ت) عند الإضافة أو الاتصال بالضمير.",
    },
    {
        "id": "pg4",
        "pertanyaan": "٤. اختر الرسم الصحيح لكلمة (مِيَاه) المتصلة بضمير الغائب:",
        "opsi": ["مِيَاهُهُ", "مِيَاتُهُ", "مِيَاهَتُهُ", "مِيَاهَةُ"],
        "jawaban": "مِيَاهُهُ",
        "penjelasan": "أصل الكلمة مِيَاهٌ (هاء أصلية)، ومع الضمير تبقى الهاء ثم يتصل ضمير الهاء (مِيَاهُهُ).",
    },
    {
        "id": "pg5",
        "pertanyaan": "٥. أيّ الكلمات التالية تجمع تكسيرًا وتُختم بتاء مربوطة؟",
        "opsi": ["أَصْوَاتٌ", "بَنَاتٌ", "قُضَاةٌ", "أَبْيَاتٌ"],
        "jawaban": "قُضَاةٌ",
        "penjelasan": "قُضَاةٌ جمع تكسير على وزن فُعَلَة (أصلها قُضَيَة) وتُكتب بالتاء المربوطة.",
    },
    {
        "id": "pg6",
        "pertanyaan": "٦. أيّ الجمل التالية تحتوي على تاء التأنيث الساكنة في الفعل الماضي؟",
        "opsi": ["كَتَبَتْ فَاطِمَةُ", "عَلَّامَةُ اللُّغَةِ", "مَكْتَبَةُ الْكُلِّيَّةِ", "حَمْزَةُ شُجَاعٌ"],
        "jawaban": "كَتَبَتْ فَاطِمَةُ",
        "penjelasan": "التاء في كَتَبَتْ علامة تأنيث ساكنة متصلة بالفعل الماضي.",
    },
]


# ==========================================
# FUNGSI BANTUAN
# ==========================================
def get_secret(key: str, default: str = "") -> str:
    try:
        val = st.secrets[key]
        return "" if val is None else str(val)
    except Exception:
        return os.environ.get(key, default)


def nilai_ikhtibari(mustawa: str, teks: dict, jawaban: str) -> dict:
    api_key = get_secret("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY belum diatur di Secrets.")

    client = genai.Client(api_key=api_key)
    bobot = teks["bobot"]
    prompt = f"""
Nilai evaluasi *Imla' Ikhtibari* mahasiswa pada BAB 6: تاء التأنيث، هاء التأنيث، التاء المربوطة والمفتوحة ({mustawa}).
Skala nilai: 0 sampai {bobot}.
Catatan khusus: {teks["catatan_penilaian"]}

KUNCI / TEKS ACUAN:
{teks["kunci"]}

JAWABAN MAHASISWA:
{jawaban}

Balas HANYA JSON valid:
{{
  "nilai_mentah": 0,
  "persen": 0,
  "ringkasan": "ringkasan singkat bahasa Indonesia",
  "koreksi": [
    {{"ditulis": "...", "seharusnya": "...", "alasan": "..."}}
  ]
}}
"""
    res = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.2),
    )
    return json.loads(res.text)


def simpan_gsheet(payload: dict) -> tuple[bool, str]:
    url = get_secret("GSHEET_WEBHOOK_URL")
    token = get_secret("GSHEET_TOKEN")
    if not url:
        return False, "GSHEET_WEBHOOK_URL belum diatur."
    try:
        r = requests.post(url, json={**payload, "token": token}, timeout=15)
        return (True, "Tersimpan ke Google Sheets.") if r.status_code == 200 else (False, f"HTTP {r.status_code}")
    except Exception as e:
        return False, f"Error: {e}"


def muat_gsheet() -> tuple[bool, pd.DataFrame | str]:
    url = get_secret("GSHEET_WEBHOOK_URL")
    token = get_secret("GSHEET_TOKEN")
    if not url:
        return False, "GSHEET_WEBHOOK_URL belum diatur."
    try:
        r = requests.get(url, params={"token": token}, timeout=15)
        if r.status_code != 200:
            return False, f"HTTP {r.status_code}"
        data = r.json()
        if not data.get("ok"):
            return False, data.get("error", "Respons tidak valid.")
        rows = data.get("rows", [])
        return True, pd.DataFrame(rows) if rows else pd.DataFrame()
    except Exception as e:
        return False, f"Error: {e}"


# ==========================================
# ANTARMUKA UTAMA
# ==========================================
st.markdown(
    """
    <div class="hero-card">
      <div style="font-size:1.75rem;font-weight:700;color:#18332c;direction:rtl;text-align:right;">خَرِيطَةُ الْإِمْلَاءِ</div>
      <div style="font-size:1.05rem;color:#3d6b5e;margin-top:4px;">الباب السادس: تاء التأنيث، هاء التأنيث، التاء المربوطة والمفتوحة — الإملاء الاختباري (Total ٤٠ درجة)</div>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_ujian, tab_pg, tab_admin = st.tabs(["📝 Evaluasi Ikhtibari", "🎯 PG (ة / ت / هـ)", "🔐 Admin"])

with tab_ujian:
    st.markdown(
        '<div class="hint-bar"><strong>Petunjuk Ujian:</strong> Perhatikan soal di bawah, lalu sembunyikan saat menuliskan jawaban akhir agar melatih ketepatan ة / ت / هـ. Matikan <em>autocorrect</em> jika perlu.</div>',
        unsafe_allow_html=True,
    )

    mustawa = st.selectbox("Pilih Mustawa Evaluasi:", list(TEKS_IKHTIBARI.keys()))
    teks = TEKS_IKHTIBARI[mustawa]

    if "sembunyikan_teks_bab6_ikhtibari" not in st.session_state:
        st.session_state.sembunyikan_teks_bab6_ikhtibari = False

    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("🙈 Sembunyikan Soal", use_container_width=True):
            st.session_state.sembunyikan_teks_bab6_ikhtibari = True
    with col_btn2:
        if st.button("👁️ Tampilkan Soal", use_container_width=True):
            st.session_state.sembunyikan_teks_bab6_ikhtibari = False

    if not st.session_state.sembunyikan_teks_bab6_ikhtibari:
        st.markdown(f'<div class="rtl-box" style="white-space:pre-line;">{teks["soal_teks"]}</div>', unsafe_allow_html=True)
    else:
        st.info("Soal disembunyikan. Silakan tulis jawaban evaluasi pada kolom di bawah.")

    with st.form("form_ikhtibari_bab6"):
        nama_nim = st.text_input("الاسم / الرقم الجامعي (Opsional):", placeholder="مثال: أحمد — 2310...")
        jawaban = st.text_area("اكتب إجابتك هنا / Jawaban Ikhtibari:", height=210, placeholder="اكتب هنا...")
        kirim = st.form_submit_button("✅ Kirim & Nilai Evaluasi", type="primary", use_container_width=True)

    if kirim:
        if not jawaban.strip():
            st.warning("Jawaban tidak boleh kosong.")
        else:
            with st.spinner("Menilai evaluasi..."):
                try:
                    hasil = nilai_ikhtibari(mustawa, teks, jawaban.strip())
                    bobot = teks["bobot"]
                    mentah = float(hasil.get("nilai_mentah", 0))
                    persen = float(hasil.get("persen", (mentah / bobot) * 100 if bobot else 0))

                    st.success(f"Nilai: **{mentah:.1f} / {bobot}** (**{persen:.1f}%**)")
                    st.write(hasil.get("ringkasan", ""))

                    for item in hasil.get("koreksi", []):
                        st.markdown(
                            f"- `{item.get('ditulis', '-')}` → **`{item.get('seharusnya', '-')}`** — _{item.get('alasan', '')}_"
                        )

                    with st.expander("📖 Kunci Jawaban & Pembahasan"):
                        st.markdown(f'<div class="rtl-box" style="white-space:pre-line;">{teks["kunci"]}</div>', unsafe_allow_html=True)
                        st.caption(teks["catatan_penilaian"])

                    ok, msg = simpan_gsheet(
                        {
                            "jenis": "Imla Ikhtibari - Bab 6 (Ta & Ha Ta'nits)",
                            "identitas": nama_nim.strip(),
                            "mustawa": mustawa,
                            "skor": round(persen, 1),
                            "jawaban": jawaban.strip(),
                            "ringkasan": f"{mentah:.1f}/{bobot} | {hasil.get('ringkasan', '')}",
                        }
                    )
                    st.caption(f"{'📁' if ok else 'ℹ️'} {msg}")
                except Exception as e:
                    st.error(f"Gagal menilai: {e}")

with tab_pg:
    st.markdown(
        '<div class="hint-bar"><strong>Latihan Jebakan (ة / ت / هـ):</strong> Pilih bentuk penulisan yang paling tepat sesuai kaidah <em>rasm</em> Bab 6, lalu kirim untuk melihat skor dan pembahasan.</div>',
        unsafe_allow_html=True,
    )

    with st.form("form_pg_bab6"):
        identitas_pg = st.text_input("الاسم / الرقم الجامعي (Opsional):", key="pg_identitas", placeholder="مثال: عائشة — 2310...")
        jawaban_pg = {}
        for soal in SOAL_PG_BAB6:
            st.markdown(f'<div class="mcq-card"><strong>{soal["pertanyaan"]}</strong></div>', unsafe_allow_html=True)
            jawaban_pg[soal["id"]] = st.radio(
                f"Pilihan {soal['id']}",
                soal["opsi"],
                key=f"radio_{soal['id']}",
                label_visibility="collapsed",
                horizontal=True,
            )
        cek_pg = st.form_submit_button("✅ Periksa & Simpan PG", type="primary", use_container_width=True)

    if cek_pg:
        benar = 0
        total = len(SOAL_PG_BAB6)
        detail_jawaban = []

        for soal in SOAL_PG_BAB6:
            pilihan = jawaban_pg[soal["id"]]
            is_ok = pilihan == soal["jawaban"]
            if is_ok:
                benar += 1
                st.success(f"{soal['pertanyaan']} — Benar: **{pilihan}**")
            else:
                st.error(f"{soal['pertanyaan']} — Jawabanmu: `{pilihan}` | Benar: **{soal['jawaban']}**")
            st.caption(f"Pembahasan: {soal['penjelasan']}")
            detail_jawaban.append(f"{soal['id']}:{pilihan}({'OK' if is_ok else 'ERR'})")

        persen_pg = (benar / total) * 100 if total else 0
        st.info(f"Skor Pilihan Ganda: **{benar} / {total}** (**{persen_pg:.1f}%**)")

        ok, msg = simpan_gsheet(
            {
                "jenis": "PG Bab 6 (ة / ت / هـ)",
                "identitas": identitas_pg.strip(),
                "mustawa": "Pilihan Ganda Jebakan",
                "skor": round(persen_pg, 1),
                "jawaban": " | ".join(detail_jawaban),
                "ringkasan": f"{benar}/{total} benar",
            }
        )
        st.caption(f"{'📁' if ok else 'ℹ️'} {msg}")

with tab_admin:
    st.markdown("### Rekap Nilai Ikhtibari (Bab 6)")
    expected_pass = get_secret("ADMIN_PASSWORD", get_secret("GSHEET_TOKEN", "kharitah-imla-ikhtibari-6"))
    pwd = st.text_input("Password Admin:", type="password")

    if pwd == expected_pass:
        if st.button("🔄 Refresh Data"):
            st.session_state.pop("df_ikhtibari_bab6", None)

        if "df_ikhtibari_bab6" not in st.session_state:
            ok, res = muat_gsheet()
            if ok:
                st.session_state.df_ikhtibari_bab6 = res
            else:
                st.session_state.df_ikhtibari_bab6 = None
                st.error(res)

        df = st.session_state.get("df_ikhtibari_bab6")
        if isinstance(df, pd.DataFrame) and not df.empty:
            view = df.copy()
            skor_col = "Skor" if "Skor" in view.columns else ("skor" if "skor" in view.columns else None)
            if skor_col:
                view["Skor"] = pd.to_numeric(view[skor_col], errors="coerce").fillna(0)
            else:
                view["Skor"] = 0.0

            benar_pct = view["Skor"].mean()
            salah_pct = max(0.0, 100.0 - benar_pct)

            k1, k2, k3 = st.columns(3)
            k1.metric("Total Masuk", len(view))
            k2.metric("Rata-rata Benar", f"{benar_pct:.1f}%")
            k3.metric("Rata-rata Salah", f"{salah_pct:.1f}%")

            st.dataframe(view, use_container_width=True)
            st.download_button(
                "📥 Download CSV",
                data=view.to_csv(index=False).encode("utf-8-sig"),
                file_name="kharitah-imla-ikhtibari-6.csv",
                mime="text/csv",
                use_container_width=True,
            )
        elif isinstance(df, pd.DataFrame):
            st.info("Belum ada data masuk.")
    elif pwd:
        st.error("Password salah.")
