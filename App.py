import html
import json
from datetime import datetime
from pathlib import Path
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from web3 import Web3

# =========================================================
# 1. KONFIGURASI HALAMAN & SISTEM DESAIN TERPADU
# =========================================================

st.set_page_config(
    page_title="LandRegistryChain — Portal Pertanahan Digital",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    /* =========================================================
       PALET WARNA TERPADU (PEMERINTAHAN & TEKNOLOGI BLOCKCHAIN)
       ========================================================= */
    :root {
        --bg-canvas: #f7f8f6;
        --bg-surface: #ffffff;
        --bg-subtle: #f1f3ef;
        --border-color: #e2e6df;
        --primary: #0f4c3a;
        --primary-mid: #14573f;
        --primary-hover: #0a3629;
        --primary-soft: #eaf4f0;
        --primary-border: #b7dccf;
        --amber-accent: #d97706;
        --amber-soft: #fffbeb;
        --amber-text: #92400e;
        --danger: #b91c1c;
        --danger-soft: #fef2f2;
        --danger-border: #fecaca;
        --text-main: #111827;
        --text-muted: #4b5563;
    }

    /* Latar Utama & Penyesuaian Ruang Atas
       Catatan: Selektor data-testid bersifat internal Streamlit dan dapat berubah antar versi */
    .stApp {
        background-color: var(--bg-canvas);
        color: var(--text-main);
    }

    /* Sembunyikan tombol Deploy & dekorasi bawaan Streamlit sebagai lapis pengaman tambahan */
    [data-testid="stAppDeployButton"],
    [data-testid="stToolbarActions"],
    #MainMenu,
    footer {
        display: none !important;
    }

    header[data-testid="stHeader"] {
        background: rgba(247, 248, 246, 0.85);
        backdrop-filter: blur(8px);
    }

    [data-testid="stMainBlockContainer"],
    .block-container {
        padding-top: 2.2rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1240px;
    }

    /* =========================================================
       SIDEBAR & MENU NAVIGASI
       Catatan: Selektor data-testid="stSidebar" & role="radiogroup" bergantung pada struktur DOM Streamlit
       ========================================================= */
    [data-testid="stSidebar"] {
        background-color: var(--bg-surface);
        border-right: 1px solid var(--border-color);
    }

    [data-testid="stSidebar"] hr {
        border-color: var(--border-color);
        margin: 0.9rem 0;
    }

    .sb-section-title {
        font-size: 11px;
        font-weight: 700;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.7px;
        margin-bottom: 8px;
    }

    /* Hilangkan bulatan radio bawaan dan ubah menjadi daftar menu navigasi */
    [data-testid="stSidebar"] div[role="radiogroup"] {
        gap: 4px;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label > div:first-child {
        display: none !important;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label {
        background-color: transparent;
        border: 1px solid transparent;
        border-left: 3px solid transparent;
        border-radius: 10px;
        padding: 10px 14px;
        margin: 0;
        transition: all 0.16s ease;
        cursor: pointer;
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
        background-color: var(--bg-subtle);
        border-color: var(--border-color);
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked),
    [data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] {
        background-color: var(--primary-soft);
        border-color: var(--primary-border);
        border-left: 4px solid var(--primary);
    }
    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) p,
    [data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] p,
    [data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) span,
    [data-testid="stSidebar"] div[role="radiogroup"] > label[data-checked="true"] span {
        color: var(--primary) !important;
        font-weight: 700 !important;
    }

    /* Kartu Status Jaringan di Sidebar */
    .sb-net-card {
        background-color: var(--bg-canvas);
        border: 1px solid var(--border-color);
        border-radius: 14px;
        padding: 12px 14px;
        margin-bottom: 10px;
    }
    .sb-net-label {
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 0.6px;
        color: var(--text-muted);
        font-weight: 600;
    }
    .sb-net-val {
        font-size: 15px;
        font-weight: 800;
        color: var(--primary);
        margin-top: 2px;
        font-variant-numeric: tabular-nums;
    }

    /* =========================================================
       BANNER HERO UTAMA
       ========================================================= */
    .hero-banner {
        background:
            radial-gradient(circle at 92% 18%, rgba(255, 255, 255, 0.08) 0%, transparent 42%),
            linear-gradient(135deg, #0b3b2d 0%, #0f4c3a 55%, #14573f 100%);
        padding: 26px 30px;
        border-radius: 16px;
        border-bottom: 3px solid var(--amber-accent);
        color: #ffffff;
        margin-bottom: 14px;
        box-shadow: 0 6px 20px rgba(15, 76, 58, 0.14);
        position: relative;
        overflow: hidden;
    }
    .hero-pattern {
        position: absolute;
        inset: 0;
        opacity: 0.07;
        background-image: radial-gradient(#ffffff 1px, transparent 1px);
        background-size: 18px 18px;
        pointer-events: none;
    }
    .hero-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        background-color: rgba(255, 255, 255, 0.12);
        border: 1px solid rgba(255, 255, 255, 0.25);
        color: #ecfdf5;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.6px;
        margin-bottom: 10px;
    }
    .hero-title {
        font-size: 25px;
        font-weight: 800;
        margin: 0;
        color: #ffffff;
        line-height: 1.25;
        letter-spacing: -0.2px;
    }
    .hero-subtitle {
        font-size: 14px;
        color: #d1fae5;
        margin-top: 6px;
        margin-bottom: 0;
        max-width: 780px;
        line-height: 1.5;
    }

    /* =========================================================
       KARTU RINGKASAN (KPI)
       ========================================================= */
    .kpi-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 14px;
        margin-top: 8px;
        margin-bottom: 18px;
    }
    @media (max-width: 960px) {
        .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    }
    @media (max-width: 540px) {
        .kpi-grid { grid-template-columns: 1fr; }
    }
    .kpi-card {
        background-color: var(--bg-surface);
        border: 1px solid var(--border-color);
        border-top: 4px solid var(--primary);
        border-radius: 14px;
        padding: 18px 20px;
        box-shadow: 0 2px 8px rgba(17, 24, 39, 0.04);
    }
    .kpi-card.emerald { border-top-color: #15803d; }
    .kpi-card.red { border-top-color: var(--danger); }
    .kpi-card.amber { border-top-color: var(--amber-accent); }

    .kpi-top {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
    }
    .kpi-title {
        font-size: 11.5px;
        font-weight: 700;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .kpi-icon {
        width: 30px;
        height: 30px;
        border-radius: 8px;
        background-color: var(--primary-soft);
        color: var(--primary);
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }
    .kpi-card.red .kpi-icon {
        background-color: var(--danger-soft);
        color: var(--danger);
    }
    .kpi-card.amber .kpi-icon {
        background-color: var(--amber-soft);
        color: var(--amber-text);
    }
    .kpi-number {
        font-size: 30px;
        font-weight: 800;
        color: var(--text-main);
        margin-top: 8px;
        line-height: 1.1;
        font-variant-numeric: tabular-nums;
    }
    .kpi-caption {
        font-size: 12px;
        color: var(--text-muted);
        margin-top: 6px;
    }

    /* =========================================================
       KARTU KONTEN & SERTIFIKAT TANAH DIGITAL
       ========================================================= */
    .surface-card {
        background-color: var(--bg-surface);
        border: 1px solid var(--border-color);
        border-radius: 16px;
        padding: 20px 22px;
        box-shadow: 0 2px 10px rgba(17, 24, 39, 0.04);
        margin-bottom: 14px;
    }

    .cert-card {
        background-color: var(--bg-surface);
        border: 2px solid var(--amber-accent);
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 6px 20px rgba(17, 24, 39, 0.06);
    }
    .cert-inner-border {
        border: 1px dashed #cbd5e1;
        border-radius: 12px;
        padding: 22px;
        background: linear-gradient(180deg, #fffdf7 0%, #ffffff 40%);
    }
    .cert-header {
        border-bottom: 2px solid var(--amber-accent);
        padding-bottom: 14px;
        margin-bottom: 18px;
        text-align: center;
    }
    .cert-title {
        color: #78350f;
        font-size: 18px;
        font-weight: 800;
        letter-spacing: 0.8px;
        margin: 6px 0 0 0;
    }
    .cert-sub {
        font-size: 12px;
        color: var(--text-muted);
        margin-top: 4px;
        font-weight: 600;
    }
    .cert-grid {
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 12px;
        margin-top: 12px;
    }
    @media (max-width: 720px) {
        .cert-grid { grid-template-columns: 1fr; }
    }
    .cert-field {
        background-color: var(--bg-canvas);
        border: 1px solid var(--border-color);
        border-radius: 10px;
        padding: 12px 14px;
    }
    .cert-field-label {
        font-size: 11px;
        color: var(--text-muted);
        text-transform: uppercase;
        font-weight: 700;
        letter-spacing: 0.4px;
    }
    .cert-field-val {
        font-size: 14px;
        color: var(--text-main);
        font-weight: 600;
        margin-top: 4px;
        word-break: break-word;
    }

    .badge-active {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        background-color: var(--primary-soft);
        color: var(--primary);
        border: 1px solid var(--primary-border);
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
    }
    .badge-revoked {
        display: inline-flex;
        align-items: center;
        gap: 5px;
        background-color: var(--danger-soft);
        color: var(--danger);
        border: 1px solid var(--danger-border);
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 700;
    }

    /* =========================================================
       KARTU BLOK JEJAK AUDIT
       ========================================================= */
    .audit-block-card {
        background-color: var(--bg-surface);
        border: 1px solid var(--border-color);
        border-left: 4px solid var(--primary);
        border-radius: 14px;
        padding: 16px 20px;
        margin-bottom: 10px;
        box-shadow: 0 2px 8px rgba(17, 24, 39, 0.04);
    }
    .audit-block-card.transfer { border-left-color: var(--amber-accent); }
    .audit-block-card.revoke { border-left-color: var(--danger); }

    /* =========================================================
       TOMBOL & INPUT SERAGAM DI SELURUH HALAMAN
       ========================================================= */
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        border: 1px solid var(--border-color);
        transition: all 0.16s ease;
    }
    .stButton > button[kind="primary"] {
        background-color: var(--primary) !important;
        border-color: var(--primary) !important;
        color: #ffffff !important;
    }
    .stButton > button[kind="primary"]:hover {
        background-color: var(--primary-hover) !important;
        border-color: var(--primary-hover) !important;
    }
</style>
""", unsafe_allow_html=True)

# =========================================================
# 2. KONEKSI WEB3.PY (SEPOLIA) & SMART CONTRACT
# =========================================================

if "SEPOLIA_RPC_URL" not in st.secrets or "CONTRACT_ADDRESS" not in st.secrets:
    st.error("Konfigurasi `SEPOLIA_RPC_URL` dan `CONTRACT_ADDRESS` belum diisi di `.streamlit/secrets.toml`.")
    st.stop()

RPC_URL = st.secrets["SEPOLIA_RPC_URL"]
RAW_CONTRACT_ADDRESS = st.secrets["CONTRACT_ADDRESS"]
PROJECT_DIR = Path(__file__).parent

ABI_CANDIDATES = [
    PROJECT_DIR / "abi" / "LandRegistryChain.json",
    PROJECT_DIR / "artifacts" / "contracts" / "LandRegistryChain.sol" / "LandRegistryChain.json",
]
ABI_PATH = next((p for p in ABI_CANDIDATES if p.exists()), None)

w3 = Web3(Web3.HTTPProvider(RPC_URL, request_kwargs={"timeout": 15}))

if not w3.is_connected():
    st.error("RPC Sepolia tidak terhubung. Periksa `SEPOLIA_RPC_URL` di `secrets.toml`.")
    st.stop()

if w3.eth.chain_id != 11155111:
    st.error(f"Jaringan salah (Chain ID: {w3.eth.chain_id}). Pastikan terhubung ke Sepolia (11155111).")
    st.stop()

if ABI_PATH is None:
    st.error("File ABI `LandRegistryChain.json` tidak ditemukan di folder `abi/` maupun `artifacts/`.")
    st.stop()

CONTRACT_ADDRESS = Web3.to_checksum_address(RAW_CONTRACT_ADDRESS)
with open(ABI_PATH, "r", encoding="utf-8") as f:
    CONTRACT_ABI = json.load(f)["abi"]

contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=CONTRACT_ABI)

try:
    bpn_admin = contract.functions.bpnAdmin().call()
except Exception:
    bpn_admin = "Tidak Terbaca"


def shorten_address(address: str, start: int = 6, end: int = 5) -> str:
    """Memendekkan alamat Ethereum (mis. 0x8385…D862f) agar rapi tanpa terpotong."""
    if not address or len(address) <= (start + end + 2):
        return address
    return f"{address[:start]}…{address[-end:]}"


def render_copyable_address_box(label: str, full_address: str, box_id: str, etherscan_url: str = ""):
    """Komponen alamat ringkas dengan tooltip alamat penuh dan tombol salin satu klik."""
    short_addr = html.escape(shorten_address(full_address))
    safe_full = html.escape(full_address)
    safe_label = html.escape(label)
    link_html = ""
    if etherscan_url:
        safe_url = html.escape(etherscan_url)
        link_html = f"""
        <a href="{safe_url}" target="_blank" title="Lihat di Sepolia Etherscan"
           style="display:inline-flex; align-items:center; justify-content:center; width:28px; height:28px; border-radius:7px; border:1px solid #e2e6df; background:#ffffff; color:#0f4c3a; text-decoration:none; flex-shrink:0;">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/>
            </svg>
        </a>
        """

    html_code = f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; margin-bottom: 2px;">
        <div style="font-size: 11px; font-weight: 700; color: #4b5563; text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 5px;">
            {safe_label}
        </div>
        <div style="display:flex; align-items:center; justify-content:space-between; gap:6px; background:#f7f8f6; border:1px solid #e2e6df; border-radius:10px; padding:6px 8px;">
            <span title="{safe_full}" style="font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12.5px; font-weight: 700; color: #111827; cursor: help;">
                {short_addr}
            </span>
            <div style="display:flex; align-items:center; gap:5px;">
                {link_html}
                <button id="btn-{box_id}" type="button" title="Salin alamat penuh: {safe_full}"
                    style="display:inline-flex; align-items:center; gap:4px; height:28px; padding:0 9px; border-radius:7px; border:1px solid #e2e6df; background:#ffffff; color:#0f4c3a; font-size:11.5px; font-weight:600; cursor:pointer;">
                    <svg id="ico-{box_id}" width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
                    </svg>
                    <span id="txt-{box_id}">Salin</span>
                </button>
            </div>
        </div>
    </div>
    <script>
        document.getElementById("btn-{box_id}").onclick = async () => {{
            try {{
                await navigator.clipboard.writeText("{safe_full}");
                const btn = document.getElementById("btn-{box_id}");
                const txt = document.getElementById("txt-{box_id}");
                btn.style.background = "#eaf4f0";
                btn.style.borderColor = "#b7dccf";
                txt.textContent = "Tersalin";
                setTimeout(() => {{
                    btn.style.background = "#ffffff";
                    btn.style.borderColor = "#e2e6df";
                    txt.textContent = "Salin";
                }}, 1500);
            }} catch (e) {{}}
        }};
    </script>
    """
    components.html(html_code, height=64)


def render_land_registry_table(df: pd.DataFrame):
    """Merender tabel Buku Tanah Digital dengan lencana status, pemendekan alamat, dan tombol salin."""
    rows_html = []
    for idx, row in df.iterrows():
        token_id = html.escape(str(row["Token ID"]))
        nib = html.escape(str(row["NIB"]))
        owner_full = str(row["Pemilik Sah"])
        owner_short = html.escape(shorten_address(owner_full))
        owner_safe = html.escape(owner_full)
        lokasi = html.escape(str(row["Lokasi Tanah"]))
        luas = f"{int(row['Luas (m²)']):,}".replace(",", ".")
        status = str(row["Status"])

        if status == "AKTIF":
            badge_html = '<span class="badge-active">AKTIF</span>'
        else:
            badge_html = '<span class="badge-revoked">DIBATALKAN</span>'

        rows_html.append(f"""
        <tr>
            <td class="col-id">#{token_id}</td>
            <td class="col-nib">{nib}</td>
            <td>
                <div class="addr-cell">
                    <span class="addr-text" title="{owner_safe}">{owner_short}</span>
                    <button type="button" class="copy-btn" data-addr="{owner_safe}" title="Salin alamat penuh: {owner_safe}">
                        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                            <rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
                        </svg>
                        <span>Salin</span>
                    </button>
                </div>
            </td>
            <td class="col-loc">{lokasi}</td>
            <td class="col-area">{luas}</td>
            <td class="col-status">{badge_html}</td>
        </tr>
        """)

    table_html = f"""
    <style>
        * {{ box-sizing: border-box; }}
        body {{
            margin: 0;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: transparent;
            color: #111827;
        }}
        .table-wrap {{
            background: #ffffff;
            border: 1px solid #e2e6df;
            border-radius: 14px;
            overflow-x: auto;
            box-shadow: 0 2px 8px rgba(17, 24, 39, 0.04);
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            min-width: 720px;
            font-size: 13.5px;
        }}
        thead th {{
            background-color: #f1f3ef;
            color: #111827;
            font-weight: 700;
            text-align: left;
            padding: 13px 16px;
            border-bottom: 1px solid #e2e6df;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 0.4px;
            white-space: nowrap;
        }}
        thead th.th-right {{ text-align: right; }}
        tbody tr:nth-child(even) {{
            background-color: #fafbf9;
        }}
        tbody tr:hover {{
            background-color: #f2f7f5;
        }}
        tbody td {{
            padding: 12px 16px;
            border-bottom: 1px solid #edf0ea;
            vertical-align: middle;
        }}
        tbody tr:last-child td {{
            border-bottom: none;
        }}
        .col-id {{
            font-weight: 700;
            color: #0f4c3a;
            white-space: nowrap;
        }}
        .col-nib {{
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-weight: 600;
            color: #1f2937;
            white-space: nowrap;
        }}
        .col-loc {{
            color: #1f2937;
            line-height: 1.4;
        }}
        .col-area {{
            text-align: right;
            font-weight: 700;
            font-variant-numeric: tabular-nums;
            color: #111827;
            white-space: nowrap;
        }}
        .col-status {{
            white-space: nowrap;
        }}
        .addr-cell {{
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }}
        .addr-text {{
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: 12.5px;
            font-weight: 600;
            color: #111827;
            background: #f1f3ef;
            padding: 3px 8px;
            border-radius: 6px;
            cursor: help;
        }}
        .copy-btn {{
            display: inline-flex;
            align-items: center;
            gap: 4px;
            padding: 3px 8px;
            border-radius: 6px;
            border: 1px solid #e2e6df;
            background: #ffffff;
            color: #0f4c3a;
            font-size: 11.5px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.15s ease;
        }}
        .copy-btn:hover {{
            background: #eaf4f0;
            border-color: #b7dccf;
        }}
        .badge-active {{
            display: inline-block;
            background-color: #eaf4f0;
            color: #0f4c3a;
            border: 1px solid #b7dccf;
            padding: 3px 11px;
            border-radius: 999px;
            font-size: 11.5px;
            font-weight: 700;
            letter-spacing: 0.3px;
        }}
        .badge-revoked {{
            display: inline-block;
            background-color: #fef2f2;
            color: #b91c1c;
            border: 1px solid #fecaca;
            padding: 3px 11px;
            border-radius: 999px;
            font-size: 11.5px;
            font-weight: 700;
            letter-spacing: 0.3px;
        }}
    </style>
    <div class="table-wrap">
        <table>
            <thead>
                <tr>
                    <th>Token ID</th>
                    <th>NIB</th>
                    <th>Pemilik Sah</th>
                    <th>Lokasi Tanah</th>
                    <th class="th-right">Luas (m²)</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                {"".join(rows_html)}
            </tbody>
        </table>
    </div>
    <script>
        document.querySelectorAll(".copy-btn").forEach((btn) => {{
            btn.addEventListener("click", async () => {{
                const fullAddr = btn.getAttribute("data-addr");
                const label = btn.querySelector("span");
                try {{
                    await navigator.clipboard.writeText(fullAddr);
                    btn.style.background = "#eaf4f0";
                    btn.style.borderColor = "#0f4c3a";
                    label.textContent = "Tersalin";
                    setTimeout(() => {{
                        btn.style.background = "#ffffff";
                        btn.style.borderColor = "#e2e6df";
                        label.textContent = "Salin";
                    }}, 1500);
                }} catch (err) {{}}
            }});
        }});
    </script>
    """
    dynamic_height = min(540, 58 + len(df) * 50)
    components.html(table_html, height=dynamic_height)


def render_metamask_tx_button(button_label: str, func_name: str, args_list: list, btn_id: str, color: str = "#0f4c3a"):
    """Komponen browser untuk mengeksekusi transaksi tulis via MetaMask (ethers.js v6)."""
    abi_json = json.dumps(CONTRACT_ABI)
    args_json = json.dumps(args_list)
    html_code = f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; margin-top: 6px;">
      <button id="{btn_id}" style="width: 100%; display: inline-flex; align-items: center; justify-content: center; gap: 8px; padding: 11px 18px; background-color: {color}; color: #ffffff; border: none; border-radius: 10px; font-size: 14px; font-weight: 600; cursor: pointer; box-shadow: 0 2px 6px rgba(17, 24, 39, 0.12);">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M21 12V7H5a2 2 0 0 1 0-4h14v4"/><path d="M3 5v14a2 2 0 0 0 2 2h16v-5"/><path d="M18 12a2 2 0 0 0 0 4h4v-4Z"/>
        </svg>
        <span>{button_label}</span>
      </button>
      <div id="status-{btn_id}" style="margin-top: 10px; font-size: 13px; color: #374151; word-break: break-all; line-height: 1.5;"></div>
    </div>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/ethers/6.13.2/ethers.umd.min.js"></script>
    <script>
      function getEthereumProvider() {{
        if (window.ethereum) return window.ethereum;
        try {{
          if (window.parent && window.parent.ethereum) return window.parent.ethereum;
        }} catch (e) {{}}
        return null;
      }}

      document.getElementById("{btn_id}").onclick = async () => {{
        const statusEl = document.getElementById("status-{btn_id}");
        const eth = getEthereumProvider();
        if (!eth) {{
          statusEl.innerHTML = "<span style='color:#b91c1c; font-weight:600;'>Ekstensi MetaMask tidak ditemukan. Pastikan ekstensi aktif di peramban.</span>";
          return;
        }}
        try {{
          statusEl.innerHTML = "Menghubungkan ke dompet MetaMask...";
          await eth.request({{ method: "eth_requestAccounts" }});

          const chainId = await eth.request({{ method: "eth_chainId" }});
          if (chainId !== "0xaa36a7") {{
            statusEl.innerHTML = "Meminta MetaMask berpindah ke jaringan Ethereum Sepolia...";
            await eth.request({{
              method: "wallet_switchEthereumChain",
              params: [{{ chainId: "0xaa36a7" }}],
            }});
          }}

          const provider = new ethers.BrowserProvider(eth);
          const signer = await provider.getSigner();
          const contract = new ethers.Contract("{CONTRACT_ADDRESS}", {abi_json}, signer);
          const args = {args_json};

          statusEl.innerHTML = "Silakan konfirmasi transaksi pada jendela pop-up MetaMask...";
          const tx = await contract["{func_name}"](...args);
          statusEl.innerHTML = "Transaksi disiarkan. Menunggu konfirmasi blok Sepolia...<br>TX Hash: <code>" + tx.hash + "</code>";
          const receipt = await tx.wait();
          statusEl.innerHTML = "<div style='background:#eaf4f0; border:1px solid #b7dccf; padding:10px 12px; border-radius:10px; color:#0f4c3a;'><b>Transaksi Tercatat di Blockchain</b><br>TX Hash: <a href='https://sepolia.etherscan.io/tx/" + receipt.hash + "' target='_blank' style='color:#0f4c3a; font-weight:600;'>" + receipt.hash + "</a><br><small>Klik tombol <b>Muat Ulang Data Blockchain</b> di sidebar untuk memperbarui data.</small></div>";
        }} catch (err) {{
          console.error(err);
          const msg = err.reason || err.shortMessage || err.message || "Transaksi dibatalkan atau gagal";
          statusEl.innerHTML = "<div style='background:#fef2f2; border:1px solid #fecaca; padding:10px 12px; border-radius:10px; color:#b91c1c;'><b>Transaksi Gagal:</b> " + msg + "</div>";
        }}
      }};
    </script>
    """
    components.html(html_code, height=145)


def fetch_all_certificates():
    """Mengambil seluruh daftar sertifikat yang sudah terdaftar dari smart contract."""
    records = []
    token_id = 1
    while True:
        try:
            data = contract.functions.sertifikats(token_id).call()
            if not data[6]:
                break
            records.append({
                "Token ID": data[0],
                "NIB": data[1],
                "Pemilik Sah": data[2],
                "Lokasi Tanah": data[3],
                "Luas (m²)": data[4],
                "Status": "AKTIF" if data[5] == 1 else "DIBATALKAN",
            })
            token_id += 1
        except Exception:
            break
    return records

# =========================================================
# 3. SIDEBAR: IDENTITAS, NAVIGASI & STATUS BLOCKCHAIN
# =========================================================

PAGES = [
    ":material/dashboard: Dashboard & Daftar Tanah",
    ":material/verified_user: Verifikasi Sertifikat Digital",
    ":material/edit_document: Registrasi & Pembatalan (BPN)",
    ":material/swap_horiz: Transfer Hak Kepemilikan",
    ":material/history: Jejak Audit Blockchain",
]

with st.sidebar:
    st.markdown("""
    <div style="display:flex; align-items:center; gap:12px; padding: 4px 2px 6px 2px;">
        <div style="width:42px; height:42px; border-radius:12px; background:#0f4c3a; color:#ffffff; display:flex; align-items:center; justify-content:center; flex-shrink:0; box-shadow: 0 3px 8px rgba(15,76,58,0.2);">
            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <path d="M3 21h18"/><path d="M5 21V7l7-4 7 4v14"/><path d="M9 21v-6h6v6"/>
            </svg>
        </div>
        <div>
            <div style="font-size:16.5px; font-weight:800; color:#111827; line-height:1.2;">LandRegistryChain</div>
            <div style="font-size:12px; color:#4b5563;">Portal Pertanahan NFT</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown("<div class='sb-section-title'>Menu Utama</div>", unsafe_allow_html=True)
    selected_page = st.radio(
        "Pilih Halaman",
        PAGES,
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("<div class='sb-section-title'>Status Jaringan Sepolia</div>", unsafe_allow_html=True)
    st.markdown(f"""
    <div class="sb-net-card">
        <div style="display:flex; justify-content:space-between; gap:8px;">
            <div>
                <div class="sb-net-label">Chain ID</div>
                <div class="sb-net-val">{w3.eth.chain_id}</div>
            </div>
            <div style="text-align:right;">
                <div class="sb-net-label">Blok Terkini</div>
                <div class="sb-net-val">#{w3.eth.block_number:,}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    render_copyable_address_box(
        label="Alamat Smart Contract",
        full_address=CONTRACT_ADDRESS,
        box_id="sb-contract",
        etherscan_url=f"https://sepolia.etherscan.io/address/{CONTRACT_ADDRESS}",
    )

    render_copyable_address_box(
        label="Otoritas Admin BPN",
        full_address=bpn_admin,
        box_id="sb-admin",
    )

    if st.button(":material/refresh: Muat Ulang Data Blockchain", use_container_width=True):
        st.rerun()

# =========================================================
# 4. BANNER HERO & BAR KONEKSI DOMPET METAMASK
# =========================================================

st.markdown("""
<div class="hero-banner">
    <div class="hero-pattern"></div>
    <div class="hero-badge">
        <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
        </svg>
        <span>ETHEREUM SEPOLIA TESTNET • ERC-721 LAND NFT</span>
    </div>
    <h1 class="hero-title">Portal Pendaftaran & Verifikasi Sertifikat Tanah Digital</h1>
    <p class="hero-subtitle">Pencatatan kepemilikan agraria berbasis Smart Contract untuk mencegah sertifikat ganda dan manipulasi riwayat hak milik.</p>
</div>
""", unsafe_allow_html=True)

metamask_html = """
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background: transparent;
  }
  .mm-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 10px;
    background: #ffffff;
    padding: 11px 16px;
    border-radius: 14px;
    border: 1px solid #e2e6df;
    box-shadow: 0 2px 8px rgba(17, 24, 39, 0.04);
  }
  .mm-left {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 10px;
  }
  .mm-right {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
  }
  .btn-mm {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 8px 14px;
    background-color: #0f4c3a;
    color: #ffffff;
    border: none;
    border-radius: 9px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    white-space: nowrap;
  }
  .btn-mm:hover { background-color: #0a3629; }
  .pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 11px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    white-space: nowrap;
  }
  .pill-disconnected {
    background: #f1f3ef;
    color: #4b5563;
    border: 1px solid #e2e6df;
  }
  .pill-connected {
    background: #eaf4f0;
    color: #0f4c3a;
    border: 1px solid #b7dccf;
  }
  .pill-amber {
    background: #fffbeb;
    color: #92400e;
    border: 1px solid #fde68a;
  }
  .pill-danger {
    background: #fef2f2;
    color: #b91c1c;
    border: 1px solid #fecaca;
  }
  .dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: currentColor;
  }
  .addr-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: #f7f8f6;
    border: 1px solid #e2e6df;
    border-radius: 8px;
    padding: 4px 9px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 12.5px;
    font-weight: 700;
    color: #111827;
  }
  .copy-mini {
    border: none;
    background: transparent;
    color: #0f4c3a;
    cursor: pointer;
    padding: 1px 3px;
    font-size: 11px;
    font-weight: 700;
  }
</style>
<div class="mm-bar">
  <div class="mm-left">
    <button id="btn-connect" class="btn-mm" type="button">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M21 12V7H5a2 2 0 0 1 0-4h14v4"/><path d="M3 5v14a2 2 0 0 0 2 2h16v-5"/><path d="M18 12a2 2 0 0 0 0 4h4v-4Z"/>
      </svg>
      <span>Hubungkan MetaMask</span>
    </button>
    <span id="conn-badge" class="pill pill-disconnected"><span class="dot"></span>Belum terhubung</span>
    <span id="addr-wrap" style="display:none;" class="addr-pill">
      <span id="short-addr" title=""></span>
      <button id="copy-mm-addr" class="copy-mini" type="button" title="Salin alamat dompet">Salin</button>
    </span>
  </div>
  <div class="mm-right">
    <span id="net-badge" class="pill pill-amber">Jaringan: Sepolia Testnet</span>
  </div>
</div>
<script>
  let currentFullAccount = "";
  function shortAddr(addr) {
    return addr.length > 13 ? addr.slice(0, 6) + "…" + addr.slice(-5) : addr;
  }
  function getEthereum() {
    if (window.ethereum) return window.ethereum;
    try {
      if (window.parent && window.parent.ethereum) return window.parent.ethereum;
    } catch (e) {}
    return null;
  }
  async function updateWalletUI(accounts) {
    const eth = getEthereum();
    currentFullAccount = accounts[0];
    const chainId = await eth.request({ method: 'eth_chainId' });

    const connBadge = document.getElementById("conn-badge");
    connBadge.className = "pill pill-connected";
    connBadge.innerHTML = '<span class="dot"></span>Terhubung';

    const addrWrap = document.getElementById("addr-wrap");
    const shortEl = document.getElementById("short-addr");
    addrWrap.style.display = "inline-flex";
    shortEl.textContent = shortAddr(currentFullAccount);
    shortEl.title = currentFullAccount;

    const netBadge = document.getElementById("net-badge");
    if (chainId === '0xaa36a7') {
      netBadge.className = "pill pill-connected";
      netBadge.textContent = "Jaringan: Sepolia Testnet";
    } else {
      netBadge.className = "pill pill-danger";
      netBadge.textContent = "Jaringan Salah (Beralih ke Sepolia)";
    }
  }
  document.getElementById("copy-mm-addr").onclick = async () => {
    if (!currentFullAccount) return;
    try {
      await navigator.clipboard.writeText(currentFullAccount);
      const btn = document.getElementById("copy-mm-addr");
      btn.textContent = "Tersalin";
      setTimeout(() => { btn.textContent = "Salin"; }, 1400);
    } catch (e) {}
  };
  async function checkWallet() {
    const eth = getEthereum();
    if (eth) {
      try {
        const accounts = await eth.request({ method: 'eth_accounts' });
        if (accounts.length > 0) await updateWalletUI(accounts);
      } catch (err) { console.error(err); }
    }
  }
  document.getElementById("btn-connect").onclick = async () => {
    const eth = getEthereum();
    if (eth) {
      try {
        const accounts = await eth.request({ method: 'eth_requestAccounts' });
        await updateWalletUI(accounts);
      } catch (err) { alert(err.message); }
    } else {
      alert("Ekstensi MetaMask tidak terdeteksi di peramban ini.");
    }
  };
  checkWallet();
</script>
"""
components.html(metamask_html, height=66)

# =========================================================
# 5. KONTEN HALAMAN BERDASARKAN MENU SIDEBAR
# =========================================================

# ---------------------------------------------------------
# HALAMAN 1: DASHBOARD & DAFTAR TANAH
# ---------------------------------------------------------
if selected_page == PAGES[0]:
    st.subheader(":material/dashboard: Ringkasan Registri & Daftar Bidang Tanah")
    all_certs = fetch_all_certificates()

    total_tanah = len(all_certs)
    total_aktif = sum(1 for c in all_certs if c["Status"] == "AKTIF")
    total_batal = sum(1 for c in all_certs if c["Status"] == "DIBATALKAN")
    pemilik_unik = len(set(c["Pemilik Sah"] for c in all_certs if c["Status"] == "AKTIF"))

    st.markdown(f"""
    <div class="kpi-grid">
        <div class="kpi-card">
            <div class="kpi-top">
                <span class="kpi-title">Total Bidang Tanah</span>
                <div class="kpi-icon">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>
                    </svg>
                </div>
            </div>
            <div class="kpi-number">{total_tanah}</div>
            <div class="kpi-caption">Seluruh sertifikat tercatat on-chain</div>
        </div>
        <div class="kpi-card emerald">
            <div class="kpi-top">
                <span class="kpi-title">Sertifikat Aktif</span>
                <div class="kpi-icon">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><polyline points="9 12 11 14 15 10"/>
                    </svg>
                </div>
            </div>
            <div class="kpi-number">{total_aktif}</div>
            <div class="kpi-caption">Status sah dan berlaku hukum</div>
        </div>
        <div class="kpi-card red">
            <div class="kpi-top">
                <span class="kpi-title">Sertifikat Dibatalkan</span>
                <div class="kpi-icon">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/>
                    </svg>
                </div>
            </div>
            <div class="kpi-number">{total_batal}</div>
            <div class="kpi-caption">Dicabut oleh otoritas BPN</div>
        </div>
        <div class="kpi-card amber">
            <div class="kpi-top">
                <span class="kpi-title">Pemilik Sah Terdaftar</span>
                <div class="kpi-icon">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>
                    </svg>
                </div>
            </div>
            <div class="kpi-number">{pemilik_unik}</div>
            <div class="kpi-caption">Entitas pemegang hak aktif</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.subheader(":material/table_view: Buku Tanah Digital (On-Chain Land Registry)")

    if all_certs:
        f1, f2 = st.columns([3, 1])
        with f1:
            keyword = st.text_input("Cari berdasarkan NIB, Lokasi, atau Alamat Pemilik:", placeholder="Ketik NIB / nama jalan / 0x...")
        with f2:
            status_filter = st.selectbox("Filter Status:", ["Semua", "AKTIF", "DIBATALKAN"])

        df = pd.DataFrame(all_certs)
        if keyword.strip():
            kw = keyword.strip().lower()
            df = df[
                df["NIB"].str.lower().str.contains(kw)
                | df["Lokasi Tanah"].str.lower().str.contains(kw)
                | df["Pemilik Sah"].str.lower().str.contains(kw)
            ]
        if status_filter != "Semua":
            df = df[df["Status"] == status_filter]

        if df.empty:
            st.markdown("""
            <div class="surface-card" style="text-align:center; padding: 32px 20px;">
                <div style="font-size:15px; font-weight:700; color:#111827;">Data pencarian tidak ditemukan</div>
                <div style="font-size:13px; color:#4b5563; margin-top:4px;">Ubah kata kunci pencarian atau atur ulang filter status ke <b>Semua</b>.</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            render_land_registry_table(df)
    else:
        st.markdown("""
        <div class="surface-card" style="text-align:center; padding: 38px 24px;">
            <div style="width:44px; height:44px; border-radius:12px; background:#eaf4f0; color:#0f4c3a; display:inline-flex; align-items:center; justify-content:center; margin-bottom:10px;">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="12" y1="18" x2="12" y2="12"/><line x1="9" y1="15" x2="15" y2="15"/>
                </svg>
            </div>
            <div style="font-size:16px; font-weight:700; color:#111827;">Belum ada sertifikat tanah terdaftar</div>
            <div style="font-size:13.5px; color:#4b5563; margin-top:4px;">Buka menu <b>Registrasi & Pembatalan (BPN)</b> di sidebar untuk menerbitkan sertifikat tanah pertama ke jaringan Sepolia.</div>
        </div>
        """, unsafe_allow_html=True)

# ---------------------------------------------------------
# HALAMAN 2: VERIFIKASI & DETAIL SERTIFIKAT DIGITAL
# ---------------------------------------------------------
elif selected_page == PAGES[1]:
    st.subheader(":material/verified_user: Verifikasi & Kutipan Sertifikat Tanah Digital")
    col_s1, col_s2 = st.columns([3, 1])
    with col_s1:
        search_id = st.number_input("Masukkan Nomor Token ID Sertifikat:", min_value=1, step=1, value=1)
    with col_s2:
        st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
        btn_cek = st.button(":material/search: Verifikasi Keabsahan", use_container_width=True, type="primary")

    if btn_cek or search_id:
        try:
            data = contract.functions.sertifikats(int(search_id)).call()
            if data[6]:
                is_active = data[5] == 1
                badge = '<span class="badge-active">VALID & AKTIF</span>' if is_active else '<span class="badge-revoked">DIBATALKAN BPN</span>'
                try:
                    token_uri = contract.functions.tokenURI(int(search_id)).call()
                except Exception:
                    token_uri = "-"

                owner_full = str(data[2])
                owner_short = html.escape(shorten_address(owner_full))
                owner_safe = html.escape(owner_full)
                nib_safe = html.escape(str(data[1]))
                lokasi_safe = html.escape(str(data[3]))
                uri_safe = html.escape(str(token_uri))
                luas_fmt = f"{int(data[4]):,}".replace(",", ".")

                st.markdown(f"""
                <div class="cert-card">
                  <div class="cert-inner-border">
                    <div class="cert-header">
                        <div style="display:inline-flex; align-items:center; justify-content:center; width:44px; height:44px; border-radius:12px; background:#fffbeb; border:1px solid #fde68a; color:#92400e;">
                            <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M3 21h18"/><path d="M5 21V7l7-4 7 4v14"/><path d="M9 21v-6h6v6"/>
                            </svg>
                        </div>
                        <h3 class="cert-title">REPUBLIK INDONESIA — BADAN PERTANAHAN NASIONAL</h3>
                        <div class="cert-sub">KUTIPAN SERTIFIKAT HAK MILIK DIGITAL (NFT TOKEN ID #{data[0]})</div>
                    </div>
                    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 14px;">
                        <div><strong>Status Legalitas:</strong> &nbsp;{badge}</div>
                        <div><strong>Nomor Identifikasi Bidang (NIB):</strong> &nbsp;<code>{nib_safe}</code></div>
                    </div>
                    <div class="cert-grid">
                        <div class="cert-field">
                            <div class="cert-field-label">Letak / Lokasi Bidang Tanah</div>
                            <div class="cert-field-val">{lokasi_safe}</div>
                        </div>
                        <div class="cert-field">
                            <div class="cert-field-label">Luas Bidang Tanah</div>
                            <div class="cert-field-val">{luas_fmt} m²</div>
                        </div>
                        <div class="cert-field">
                            <div class="cert-field-label">Pemegang Hak / Pemilik Sah</div>
                            <div class="cert-field-val" title="{owner_safe}">
                                <code style="font-size:13px;">{owner_short}</code>
                                <div style="font-size:11.5px; color:#4b5563; font-weight:500; margin-top:3px;">{owner_safe}</div>
                            </div>
                        </div>
                        <div class="cert-field">
                            <div class="cert-field-label">Metadata / Hash Dokumen</div>
                            <div class="cert-field-val"><code>{uri_safe}</code></div>
                        </div>
                    </div>
                  </div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.warning(f"Sertifikat dengan Token ID **#{search_id}** belum terdaftar di jaringan Sepolia.")
        except Exception as e:
            st.error(f"Gagal membaca data dari smart contract: {e}")

# ---------------------------------------------------------
# HALAMAN 3: REGISTRASI & PEMBATALAN (OTORITAS BPN)
# ---------------------------------------------------------
elif selected_page == PAGES[2]:
    st.subheader(":material/edit_document: Layanan Otoritas Pertanahan (Khusus Admin BPN)")
    st.info(f"**Kontrol Akses On-Chain:** Fungsi pada halaman ini hanya dapat dieksekusi oleh alamat wallet Admin BPN (`{shorten_address(bpn_admin)}` — `{bpn_admin}`).")

    col_mint, col_revoke = st.columns([3, 2], gap="large")

    with col_mint:
        st.markdown("#### 1. Penerbitan Sertifikat Baru (*Mint NFT*)")
        nib_in = st.text_input("NIB (Nomor Identifikasi Bidang)", value="32.09.01.001.2026")
        lokasi_in = st.text_input("Lokasi Lengkap Bidang Tanah", value="Jl. Tuparev No. 70, Cirebon")
        c_sub1, c_sub2 = st.columns(2)
        with c_sub1:
            luas_in = st.number_input("Luas Bidang Tanah (m²)", min_value=1, value=250, step=10)
        with c_sub2:
            uri_in = st.text_input("Metadata / IPFS URI", value="ipfs://QmSertifikatTanah001")
        pemilik_in = st.text_input("Alamat Wallet Pemilik Sah (0x...)", value="0x46c7cAd745B60D9D7d2A481C72Aa1F374db0f519")

        if not nib_in.strip() or not lokasi_in.strip() or not Web3.is_address(pemilik_in.strip()):
            st.warning("Pastikan NIB, Lokasi, dan Alamat Wallet Pemilik (0x...) sudah terisi dengan benar.")
        else:
            target_addr = Web3.to_checksum_address(pemilik_in.strip())
            render_metamask_tx_button(
                button_label="Terbitkan Sertifikat via MetaMask",
                func_name="mintCertificate",
                args_list=[nib_in.strip(), target_addr, lokasi_in.strip(), int(luas_in), uri_in.strip()],
                btn_id="btn-mint-tx",
                color="#0f4c3a",
            )

    with col_revoke:
        st.markdown("#### 2. Pembatalan Sertifikat (*Revoke*)")
        st.caption("Digunakan untuk mencabut keabsahan sertifikat akibat sengketa hukum atau kesalahan administratif.")
        revoke_id = st.number_input("Token ID yang Dibatalkan", min_value=1, step=1, value=1)
        alasan_in = st.text_area("Alasan Pembatalan Resmi", placeholder="Contoh: Putusan Pengadilan Negeri terkait sengketa batas lahan", height=115)

        if not alasan_in.strip():
            st.caption("Isi alasan pembatalan terlebih dahulu untuk mengaktifkan tombol transaksi.")
        else:
            render_metamask_tx_button(
                button_label="Cabut & Batalkan Sertifikat",
                func_name="revokeCertificate",
                args_list=[int(revoke_id), alasan_in.strip()],
                btn_id="btn-revoke-tx",
                color="#b91c1c",
            )

# ---------------------------------------------------------
# HALAMAN 4: TRANSFER HAK KEPEMILIKAN
# ---------------------------------------------------------
elif selected_page == PAGES[3]:
    st.subheader(":material/swap_horiz: Peralihan / Pemindahan Hak Kepemilikan Tanah")
    st.info("**Proteksi Anti-Mafia Tanah:** Sistem memverifikasi secara ganda bahwa pengirim transaksi adalah pemegang sah token NFT sekaligus pemilik tercatat di buku tanah kontrak.")

    col_tr1, col_tr2 = st.columns([1, 1], gap="large")

    with col_tr1:
        st.markdown("#### Formulir Pengalihan Hak")
        tr_id = st.number_input("Token ID Sertifikat yang Dialihkan", min_value=1, step=1, value=1)
        receiver_in = st.text_input("Alamat Wallet Pemilik Baru (Penerima 0x...)", placeholder="0x...")

        if not Web3.is_address(receiver_in.strip()):
            st.caption("Masukkan alamat wallet penerima yang valid (`0x...`) untuk mengaktifkan tombol transfer.")
        else:
            r_addr = Web3.to_checksum_address(receiver_in.strip())
            render_metamask_tx_button(
                button_label="Tandatangani Transfer Kepemilikan",
                func_name="transferCertificateOwnership",
                args_list=[int(tr_id), r_addr],
                btn_id="btn-transfer-tx",
                color="#0f4c3a",
            )

    with col_tr2:
        st.markdown("#### Pratinjau Objek Sertifikat")
        try:
            preview = contract.functions.sertifikats(int(tr_id)).call()
            if preview[6]:
                is_prev_active = preview[5] == 1
                status_badge = '<span class="badge-active">AKTIF (Dapat Ditransfer)</span>' if is_prev_active else '<span class="badge-revoked">DIBATALKAN (Tidak Dapat Ditransfer)</span>'
                prev_owner = str(preview[2])
                st.markdown(f"""
                <div class="surface-card">
                    <div class="cert-field-label">NIB & Lokasi</div>
                    <div class="cert-field-val">{html.escape(str(preview[1]))} — {html.escape(str(preview[3]))}</div>
                    <hr style="margin:12px 0; border-color:#e2e6df;">
                    <div class="cert-field-label">Pemilik Saat Ini (Wajib Penandatangan)</div>
                    <div class="cert-field-val" title="{html.escape(prev_owner)}">
                        <code>{html.escape(shorten_address(prev_owner))}</code>
                        <div style="font-size:11.5px; color:#4b5563; font-weight:500; margin-top:3px;">{html.escape(prev_owner)}</div>
                    </div>
                    <hr style="margin:12px 0; border-color:#e2e6df;">
                    <div class="cert-field-label">Status Dokumen</div>
                    <div style="margin-top:6px;">{status_badge}</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.warning(f"Token ID #{tr_id} belum terdaftar di blockchain.")
        except Exception as e:
            st.error(f"Gagal memuat pratinjau sertifikat: {e}")

# ---------------------------------------------------------
# HALAMAN 5: JEJAK AUDIT BLOCKCHAIN
# ---------------------------------------------------------
elif selected_page == PAGES[4]:
    st.subheader(":material/history: Jejak Audit & Riwayat Kepemilikan Kriptografis")
    h1, h2 = st.columns([3, 1])
    with h1:
        hist_id = st.number_input("Masukkan Token ID untuk Menelusuri Rantai Blok:", min_value=1, step=1, value=1, key="hist_token")
    with h2:
        st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
        btn_hist = st.button(":material/search: Telusuri Riwayat", use_container_width=True, type="primary")

    if btn_hist or hist_id:
        try:
            history = contract.functions.getHistoryByTokenId(int(hist_id)).call()
            if history:
                st.caption(f"Ditemukan **{len(history)}** catatan blok transaksi untuk Sertifikat Token ID **#{hist_id}**:")
                for idx, blk in enumerate(history):
                    aksi = str(blk[0])
                    card_cls = "transfer" if aksi == "TRANSFER" else ("revoke" if aksi == "REVOKE" else "")
                    badge_cls = "badge-revoked" if aksi == "REVOKE" else "badge-active"
                    waktu = datetime.fromtimestamp(blk[8]).strftime("%d %b %Y, %H:%M:%S WIB")
                    dari_full = str(blk[3])
                    ke_full = str(blk[4])

                    st.markdown(f"""
                    <div class="audit-block-card {card_cls}">
                        <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin-bottom:10px;">
                            <div style="display:flex; align-items:center; gap:8px;">
                                <span style="font-weight:800; font-size:15px; color:#111827;">BLOK #{idx+1}</span>
                                <span class="{badge_cls}">{html.escape(aksi)}</span>
                            </div>
                            <span style="font-size:12px; color:#4b5563; font-weight:600;">{waktu}</span>
                        </div>
                        <div style="font-size:13px; color:#374151; line-height:1.7;">
                            <strong>NIB:</strong> <code>{html.escape(str(blk[2]))}</code> &nbsp;|&nbsp; <strong>Keterangan:</strong> {html.escape(str(blk[5]))}<br>
                            <strong>Dari:</strong> <code title="{html.escape(dari_full)}">{html.escape(shorten_address(dari_full))}</code> <span style="font-size:11.5px; color:#6b7280;">({html.escape(dari_full)})</span><br>
                            <strong>Ke:</strong> <code title="{html.escape(ke_full)}">{html.escape(shorten_address(ke_full))}</code> <span style="font-size:11.5px; color:#6b7280;">({html.escape(ke_full)})</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    with st.expander(f"Lihat Hash Kriptografi Blok #{idx+1}"):
                        st.caption("Previous Hash:")
                        st.code(blk[6].hex(), language="text")
                        st.caption("Current Hash:")
                        st.code(blk[7].hex(), language="text")
            else:
                st.info(f"Belum ada riwayat transaksi untuk Token ID #{hist_id}.")
        except Exception as e:
            st.error(f"Gagal memuat riwayat audit: {e}")