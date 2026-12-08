import json
from datetime import datetime
from pathlib import Path
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from web3 import Web3

# =========================================================
# 1. KONFIGURASI HALAMAN & STYLES
# =========================================================

st.set_page_config(
    page_title="LandRegistryChain - Portal Pertanahan Digital",
    page_icon="📜",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    .main { background-color: #f8f9fa; }
    .header-card {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 24px;
        border-radius: 12px;
        color: white;
        margin-bottom: 20px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    .header-title { font-size: 28px; font-weight: 700; margin: 0; color: #ffffff; }
    .header-subtitle { font-size: 14px; color: #e0e6ed; margin-top: 5px; }
    .cert-card {
        background-color: #ffffff;
        border: 2px solid #dfb15b;
        border-radius: 12px;
        padding: 24px;
        box-shadow: 0 6px 12px rgba(0,0,0,0.08);
    }
    .cert-header {
        border-bottom: 2px dashed #dfb15b;
        padding-bottom: 12px;
        margin-bottom: 16px;
        text-align: center;
    }
    .cert-title { color: #8b6b23; font-weight: 800; letter-spacing: 1px; margin: 0; }
    .badge-active {
        background-color: #28a745; color: white; padding: 4px 12px;
        border-radius: 20px; font-size: 12px; font-weight: bold;
    }
    .badge-revoked {
        background-color: #dc3545; color: white; padding: 4px 12px;
        border-radius: 20px; font-size: 12px; font-weight: bold;
    }
    .stButton>button { border-radius: 8px; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

# =========================================================
# 2. KONEKSI WEB3.PY (SEPOLIA) & SMART CONTRACT
# =========================================================

RPC_URL = st.secrets["SEPOLIA_RPC_URL"]
RAW_CONTRACT_ADDRESS = st.secrets["CONTRACT_ADDRESS"]
PROJECT_DIR = Path(__file__).parent
ABI_PATH = PROJECT_DIR / "abi" / "LandRegistryChain.json"

w3 = Web3(Web3.HTTPProvider(RPC_URL, request_kwargs={"timeout": 15}))

if not w3.is_connected():
    st.error("🚨 RPC Sepolia tidak terhubung. Periksa SEPOLIA_RPC_URL di secrets.toml.")
    st.stop()

if w3.eth.chain_id != 11155111:
    st.error(f"🚨 Jaringan salah (Chain ID: {w3.eth.chain_id}). Pastikan terhubung ke Sepolia (11155111).")
    st.stop()

if not ABI_PATH.exists():
    st.error("⚠️ File abi/LandRegistryChain.json tidak ditemukan. Salin artifact JSON ke folder abi/.")
    st.stop()

CONTRACT_ADDRESS = Web3.to_checksum_address(RAW_CONTRACT_ADDRESS)
with open(ABI_PATH, "r") as f:
    CONTRACT_ABI = json.load(f)["abi"]

contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=CONTRACT_ABI)

try:
    bpn_admin = contract.functions.bpnAdmin().call()
except Exception:
    bpn_admin = "Unknown"


def render_metamask_tx_button(button_label: str, func_name: str, args_list: list, btn_id: str, color: str = "#1e3c72"):
    """Komponen browser untuk mengeksekusi transaksi tulis via MetaMask (ethers.js v6)."""
    abi_json = json.dumps(CONTRACT_ABI)
    args_json = json.dumps(args_list)
    html_code = f"""
    <div style="font-family: sans-serif; margin-top: 8px;">
      <button id="{btn_id}" style="width: 100%; padding: 11px 18px; background-color: {color}; color: white; border: none; border-radius: 8px; font-size: 15px; font-weight: bold; cursor: pointer;">
        {button_label}
      </button>
      <div id="status-{btn_id}" style="margin-top: 10px; font-size: 13px; color: #2d3748; word-break: break-all;"></div>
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
          statusEl.innerHTML = "<span style='color:#e53e3e;'>❌ Ekstensi MetaMask tidak ditemukan! Pastikan akses iframe diizinkan atau refresh halaman.</span>";
          return;
        }}
        try {{
          statusEl.innerHTML = "⏳ Menghubungkan ke MetaMask...";
          await eth.request({{ method: "eth_requestAccounts" }});

          const chainId = await eth.request({{ method: "eth_chainId" }});
          if (chainId !== "0xaa36a7") {{
            statusEl.innerHTML = "🔄 Meminta MetaMask berpindah ke jaringan Sepolia...";
            await eth.request({{
              method: "wallet_switchEthereumChain",
              params: [{{ chainId: "0xaa36a7" }}],
            }});
          }}

          const provider = new ethers.BrowserProvider(eth);
          const signer = await provider.getSigner();
          const contract = new ethers.Contract("{CONTRACT_ADDRESS}", {abi_json}, signer);
          const args = {args_json};

          statusEl.innerHTML = "🦊 Silakan konfirmasi transaksi pada pop-up MetaMask...";
          const tx = await contract["{func_name}"](...args);
          statusEl.innerHTML = "⛏️ Transaksi dikirim! Menunggu konfirmasi blok Sepolia...<br>TX Hash: <code>" + tx.hash + "</code>";
          const receipt = await tx.wait();
          statusEl.innerHTML = "<span style='color:#2f855a; font-weight:bold;'>✅ Transaksi Berhasil!</span><br>TX Hash: <a href='https://sepolia.etherscan.io/tx/" + receipt.hash + "' target='_blank'>" + receipt.hash + "</a><br><i>Klik tombol 'Muat Ulang Data Blockchain' di sidebar untuk melihat perubahan.</i>";
        }} catch (err) {{
          console.error(err);
          const msg = err.reason || err.shortMessage || err.message || "Transaksi dibatalkan/gagal";
          statusEl.innerHTML = "<span style='color:#e53e3e;'>❌ Gagal: " + msg + "</span>";
        }}
      }};
    </script>
    """
    components.html(html_code, height=130)


def fetch_all_certificates():
    """Mengambil seluruh daftar sertifikat yang sudah terdaftar dari smart contract."""
    records = []
    token_id = 1
    while True:
        try:
            data = contract.functions.sertifikats(token_id).call()
            if not data[6]:  # isExist == False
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
# 3. SIDEBAR STATUS JARINGAN & KONTRAK
# =========================================================

with st.sidebar:
    st.image("https://img.icons8.com/color/96/land-sales.png", width=70)
    st.title("LandRegistryChain")
    st.caption("Sistem Anti-Mafia Tanah Berbasis NFT (Sepolia Testnet)")
    st.divider()

    st.markdown("### 🌐 Status Blockchain")
    col_sb1, col_sb2 = st.columns(2)
    col_sb1.metric("Chain ID", w3.eth.chain_id)
    col_sb2.metric("Block", w3.eth.block_number)

    st.markdown("### 📍 Smart Contract")
    st.caption("Alamat Kontrak Aktif (Sepolia):")
    st.code(CONTRACT_ADDRESS, language="text")
    st.markdown(f"[🔎 Lihat di Sepolia Etherscan](https://sepolia.etherscan.io/address/{CONTRACT_ADDRESS})")
    st.caption("Otoritas Admin BPN:")
    st.code(bpn_admin, language="text")

    if st.button("🔄 Muat Ulang Data Blockchain", use_container_width=True):
        st.rerun()

# =========================================================
# 4. HEADER & WALLET CONNECTION
# =========================================================

st.markdown("""
<div class="header-card">
    <h1 class="header-title">📜 Portal Pendaftaran & Verifikasi Tanah Digital</h1>
    <p class="header-subtitle">Implementasi UI LandRegistryChain (Ethereum Sepolia) — Transparansi Kepemilikan & Audit Pertanahan</p>
</div>
""", unsafe_allow_html=True)

metamask_html = """
<div style="font-family: sans-serif; display: flex; align-items: center; background: #ffffff; padding: 12px; border-radius: 8px; border: 1px solid #e0e6ed; margin-bottom: 16px;">
  <button id="btn-connect" style="padding: 9px 18px; background-color: #f6851b; color: white; border: none; border-radius: 6px; font-weight: bold; cursor: pointer;">
    🦊 Connect MetaMask
  </button>
  <span id="wallet-addr" style="margin-left: 15px; color: #4a5568; font-size: 14px; font-weight: 600;">Status Wallet: Belum Terhubung</span>
</div>
<script>
  function getEthereum() {
    if (window.ethereum) return window.ethereum;
    try {
      if (window.parent && window.parent.ethereum) return window.parent.ethereum;
    } catch (e) {}
    return null;
  }
  async function updateWalletUI(accounts) {
    const eth = getEthereum();
    const chainId = await eth.request({ method: 'eth_chainId' });
    const netText = chainId === '0xaa36a7' ? 'Sepolia ✅' : 'Bukan Sepolia ⚠️ (Ganti ke Sepolia)';
    document.getElementById("wallet-addr").innerHTML = "🟢 Wallet: <code style='color:#2b6cb0'>" + accounts[0] + "</code> | Jaringan: <b>" + netText + "</b>";
  }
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
      alert("Ekstensi MetaMask tidak terdeteksi!");
    }
  };
  checkWallet();
</script>
"""
components.html(metamask_html, height=72)

# =========================================================
# 5. NAVIGASI 5 HALAMAN
# =========================================================

tab_dash, tab_detail, tab_mint, tab_transfer, tab_history = st.tabs([
    "📊 Dashboard & Daftar Tanah",
    "🔍 Detail Sertifikat",
    "✍️ Registrasi & Pembatalan (BPN)",
    "🔄 Transfer Kepemilikan",
    "📜 Riwayat Audit Blockchain",
])

# ---------------------------------------------------------
# PAGE 1: DASHBOARD & DATA MANAGEMENT
# ---------------------------------------------------------
with tab_dash:
    st.subheader("Ringkasan Sistem & Daftar Bidang Tanah Terdaftar")
    all_certs = fetch_all_certificates()

    total_tanah = len(all_certs)
    total_aktif = sum(1 for c in all_certs if c["Status"] == "AKTIF")
    total_batal = sum(1 for c in all_certs if c["Status"] == "DIBATALKAN")
    pemilik_unik = len(set(c["Pemilik Sah"] for c in all_certs if c["Status"] == "AKTIF"))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total Bidang Tanah", total_tanah)
    m2.metric("Sertifikat Aktif", total_aktif)
    m3.metric("Sertifikat Dibatalkan", total_batal)
    m4.metric("Pemilik Terdaftar", pemilik_unik)

    st.divider()
    st.markdown("#### 📋 Tabel Data Sertifikat Tanah (On-Chain Land Registry)")
    if all_certs:
        df = pd.DataFrame(all_certs)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada bidang tanah yang didaftarkan di kontrak Sepolia ini. Silakan terbitkan sertifikat pertama melalui tab **Registrasi & Pembatalan (BPN)**.")

# ---------------------------------------------------------
# PAGE 2: DETAIL DATA SERTIFIKAT
# ---------------------------------------------------------
with tab_detail:
    st.subheader("Detail & Verifikasi Keabsahan Sertifikat")
    col_s1, col_s2 = st.columns([3, 1])
    with col_s1:
        search_id = st.number_input("Masukkan Token ID Sertifikat:", min_value=1, step=1, value=1)
    with col_s2:
        st.markdown("<br>", unsafe_allow_html=True)
        btn_cek = st.button("🔎 Cari Sertifikat", use_container_width=True, type="primary")

    if btn_cek or search_id:
        try:
            data = contract.functions.sertifikats(int(search_id)).call()
            if data[6]:
                is_active = data[5] == 1
                badge = '<span class="badge-active">VALID & AKTIF</span>' if is_active else '<span class="badge-revoked">DIBATALKAN</span>'
                st.markdown(f"""
                <div class="cert-card">
                    <div class="cert-header">
                        <h3 class="cert-title">REPUBLIK INDONESIA — BADAN PERTANAHAN NASIONAL</h3>
                        <p style="margin:4px 0 0 0; font-size: 13px; color: #666;">SERTIFIKAT HAK MILIK DIGITAL (NFT TOKEN ID #{data[0]})</p>
                    </div>
                    <div style="display: flex; justify-content: space-between; margin-bottom: 12px;">
                        <div><strong>Status Dokumen:</strong> {badge}</div>
                        <div><strong>NIB:</strong> <code>{data[1]}</code></div>
                    </div>
                    <hr style="border: none; border-top: 1px solid #eee;">
                    <p><strong>📍 Lokasi Bidang Tanah:</strong><br>{data[3]}</p>
                    <p><strong>📐 Luas Bidang Tanah:</strong><br>{data[4]} m²</p>
                    <p><strong>👤 Pemilik Sah (Pemegang Hak):</strong><br><code>{data[2]}</code></p>
                </div>
                """, unsafe_allow_html=True)
            else:
                st.warning(f"⚠️ Sertifikat dengan Token ID #{search_id} belum terdaftar di blockchain.")
        except Exception as e:
            st.error(f"Gagal membaca data kontrak: {e}")

# ---------------------------------------------------------
# PAGE 3: FORM INPUT (MINTING & REVOKE BY BPN)
# ---------------------------------------------------------
with tab_mint:
    st.subheader("Registrasi Sertifikat Tanah Baru (Otoritas BPN)")
    st.caption(f"Pastikan wallet MetaMask yang aktif adalah Admin BPN: `{bpn_admin}`")
    c1, c2 = st.columns(2)
    with c1:
        nib_in = st.text_input("NIB (Nomor Identifikasi Bidang)", value="32.09.01.001.2026")
        lokasi_in = st.text_input("Lokasi Lengkap Bidang Tanah", value="Jl. Tuparev No. 70, Cirebon")
    with c2:
        luas_in = st.number_input("Luas Bidang Tanah (m²)", min_value=1, value=250, step=10)
        pemilik_in = st.text_input("Alamat Wallet Pemilik Sah (0x...)", value="0x46c7cAd745B60D9D7d2A481C72Aa1F374db0f519")
    uri_in = st.text_input("Hash / Metadata URI Dokumen", value="ipfs://QmSertifikatTanah001")

    if not nib_in.strip() or not lokasi_in.strip() or not Web3.is_address(pemilik_in.strip()):
        st.warning("⚠️ Lengkapi NIB, Lokasi, dan pastikan Alamat Wallet Pemilik valid (0x...).")
    else:
        target_addr = Web3.to_checksum_address(pemilik_in.strip())
        render_metamask_tx_button(
            button_label="🦊 Terbitkan Sertifikat via MetaMask (Mint NFT)",
            func_name="mintCertificate",
            args_list=[nib_in.strip(), target_addr, lokasi_in.strip(), int(luas_in), uri_in.strip()],
            btn_id="btn-mint-tx",
            color="#1e3c72"
        )

    st.divider()
    st.subheader("Pembatalan Sertifikat Bermasalah (Revoke — Khusus BPN)")
    r1, r2 = st.columns([1, 2])
    with r1:
        revoke_id = st.number_input("Token ID yang Dibatalkan", min_value=1, step=1, value=1)
    with r2:
        alasan_in = st.text_input("Alasan Pembatalan Resmi", placeholder="Contoh: Putusan Pengadilan Sengketa Lahan")

    if not alasan_in.strip():
        st.caption("Isi alasan pembatalan terlebih dahulu untuk mengaktifkan tombol transaksi.")
    else:
        render_metamask_tx_button(
            button_label="🦊 Batalkan Sertifikat via MetaMask (Revoke)",
            func_name="revokeCertificate",
            args_list=[int(revoke_id), alasan_in.strip()],
            btn_id="btn-revoke-tx",
            color="#c53030"
        )

# ---------------------------------------------------------
# PAGE 4: OWNERSHIP TRANSFER
# ---------------------------------------------------------
with tab_transfer:
    st.subheader("Pemindahan Hak Kepemilikan Sertifikat")
    st.info("🛡️ Proteksi Anti-Mafia: Transaksi ditandatangani langsung oleh pemilik sah melalui MetaMask.")

    tr_id = st.number_input("Token ID Sertifikat", min_value=1, step=1, value=1)
    receiver_in = st.text_input("Alamat Wallet Pemilik Baru (Penerima 0x...)", placeholder="0x...")

    if not Web3.is_address(receiver_in.strip()):
        st.caption("Masukkan alamat wallet penerima yang valid (0x...) untuk memunculkan tombol transfer.")
    else:
        r_addr = Web3.to_checksum_address(receiver_in.strip())
        render_metamask_tx_button(
            button_label="🦊 Proses Transfer Kepemilikan via MetaMask",
            func_name="transferCertificateOwnership",
            args_list=[int(tr_id), r_addr],
            btn_id="btn-transfer-tx",
            color="#2f855a"
        )

# ---------------------------------------------------------
# PAGE 5: OWNERSHIP HISTORY (IMMUTABLE AUDIT LOG)
# ---------------------------------------------------------
with tab_history:
    st.subheader("Riwayat Kepemilikan & Jejak Audit Kriptografis")
    h1, h2 = st.columns([3, 1])
    with h1:
        hist_id = st.number_input("Masukkan Token ID untuk Melihat Riwayat:", min_value=1, step=1, value=1, key="hist_token")
    with h2:
        st.markdown("<br>", unsafe_allow_html=True)
        btn_hist = st.button("📜 Muat Riwayat", use_container_width=True)

    if btn_hist or hist_id:
        try:
            history = contract.functions.getHistoryByTokenId(int(hist_id)).call()
            if history:
                for idx, blk in enumerate(history):
                    aksi = blk[0]
                    icon = "🟢" if aksi == "MINT" else ("🔵" if aksi == "TRANSFER" else "🔴")
                    waktu = datetime.fromtimestamp(blk[8]).strftime("%Y-%m-%d %H:%M:%S")
                    with st.expander(f"{icon} Blok #{idx+1} | {aksi} — {waktu}", expanded=True):
                        col_a, col_b = st.columns(2)
                        with col_a:
                            st.write(f"**NIB:** `{blk[2]}`")
                            st.write(f"**Dari:** `{blk[3]}`")
                            st.write(f"**Ke:** `{blk[4]}`")
                            st.write(f"**Keterangan:** {blk[5]}")
                        with col_b:
                            st.write("**Previous Hash:**")
                            st.code(blk[6].hex(), language="text")
                            st.write("**Current Hash:**")
                            st.code(blk[7].hex(), language="text")
            else:
                st.info(f"Belum ada riwayat transaksi untuk Token ID #{hist_id}.")
        except Exception as e:
            st.error(f"Gagal memuat riwayat audit: {e}")