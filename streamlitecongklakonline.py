import streamlit as st
import time

# --- KONFIGURASI HALAMAN ---
st.set_page_config(
    page_title="CO - Congklak Online",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# --- CSS CUSTOM UNTUK TAMPILAN BULAT ---
st.markdown("""
<style>
    div.stButton > button:first-child {
        border-radius: 50%;
        height: 80px;
        width: 80px;
        font-size: 20px;
        font-weight: bold;
        border: 2px solid #2c3e50;
    }
    .lumbung-box {
        padding: 20px;
        background-color: #ecf0f1;
        border-radius: 15px;
        text-align: center;
        border: 3px solid #7f8c8d;
    }
    .big-font { font-size: 30px !important; font-weight: bold; }
    .timer-box {
        padding: 10px;
        border-radius: 10px;
        text-align: center;
        font-size: 24px;
        font-weight: bold;
        color: white;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# --- INITIALIZATION STATE (VARIABEL MEMORI) ---
if 'papan' not in st.session_state:
    # Inisialisasi Papan: Index 0-6 (P1), 7 (Lumbung P1), 8-14 (P2), 15 (Lumbung P2)
    papan_awal = [7] * 16
    papan_awal[7] = 0
    papan_awal[15] = 0
    st.session_state.papan = papan_awal
    st.session_state.giliran = 1  # 1 atau 2
    st.session_state.game_over = False
    st.session_state.logs = ["Game Dimulai..."]
    st.session_state.start_time = time.time() # Waktu mulai giliran
    st.session_state.last_move_msg = ""

# --- FUNGSI LOGIKA ---

def ganti_giliran():
    st.session_state.giliran = 2 if st.session_state.giliran == 1 else 1
    st.session_state.start_time = time.time()
    st.rerun()

def cek_waktu():
    """Mengecek apakah waktu 5 detik sudah habis saat user klik"""
    durasi = time.time() - st.session_state.start_time
    if durasi > 5:
        pemain = "P1" if st.session_state.giliran == 1 else "P2"
        st.session_state.logs.append(f"TIMEOUT! {pemain} telat ({durasi:.1f}s). Ganti Giliran.")
        st.toast(f"WAKTU HABIS! Giliran {pemain} hangus.", icon="⏰")
        ganti_giliran()
        return False
    return True

def jalankan_logika(index_pilihan):
    # 1. Cek Waktu Dulu
    if not cek_waktu():
        return

    # 2. Ambil Biji
    genggaman = st.session_state.papan[index_pilihan]
    st.session_state.papan[index_pilihan] = 0
    
    posisi = index_pilihan
    pemain_sekarang = st.session_state.giliran
    
    # 3. Distribusi (Looping tanpa animasi delay agar cepat di web)
    while genggaman > 0:
        posisi = (posisi + 1) % 16
        
        # Skip lumbung lawan
        if pemain_sekarang == 1 and posisi == 15: continue
        if pemain_sekarang == 2 and posisi == 7: continue
        
        st.session_state.papan[posisi] += 1
        genggaman -= 1
    
    # 4. Cek Posisi Terakhir
    next_turn = True
    lumbung_sendiri = 7 if pemain_sekarang == 1 else 15
    
    # A. Jatuh di lumbung sendiri (Main Lagi)
    if posisi == lumbung_sendiri:
        if not cek_sisi_kosong():
            st.toast("Masuk Lumbung! Jalan Lagi.", icon="🎉")
            next_turn = False
            st.session_state.start_time = time.time() # Reset waktu buat jalan lagi
        
    # B. Jatuh di lubang kosong di sisi sendiri (Tembak)
    elif st.session_state.papan[posisi] == 1:
        milik_p1 = 0 <= posisi <= 6
        milik_p2 = 8 <= posisi <= 14
        
        if (pemain_sekarang == 1 and milik_p1) or (pemain_sekarang == 2 and milik_p2):
            seberang = 14 - posisi
            if st.session_state.papan[seberang] > 0:
                ambil = st.session_state.papan[seberang] + 1
                st.session_state.papan[seberang] = 0
                st.session_state.papan[posisi] = 0
                st.session_state.papan[lumbung_sendiri] += ambil
                st.toast(f"TEMBAK! Dapat {ambil} biji.", icon="🎯")
    
    # C. Jatuh di lubang isi (Jalan sambung / Estafet)
    elif st.session_state.papan[posisi] > 1:
        # Rekursif logika (di Streamlit kita lakukan dalam satu flow)
        # Kita panggil fungsi ini lagi secara internal untuk posisi baru
        # Tapi hati-hati max recursion, kita pakai loop manual saja di sini jika perlu
        # Untuk kesederhanaan versi web, kita buat otomatis lanjut:
        st.session_state.logs.append(f"Estafet dari lubang {posisi}...")
        jalankan_logika(posisi)
        return # Keluar dari fungsi ini karena sudah dilanjut di rekursif

    # 5. Log & Ganti Giliran
    pemain_nama = "P1" if pemain_sekarang == 1 else "P2"
    durasi = time.time() - st.session_state.start_time
    st.session_state.logs.append(f"Langkah {pemain_nama}: Selesai dalam {durasi:.1f}s")
    
    if cek_sisi_kosong():
        selesaikan_game()
    elif next_turn:
        ganti_giliran()
    else:
        st.rerun()

def cek_sisi_kosong():
    sisi_p1 = sum(st.session_state.papan[0:7])
    sisi_p2 = sum(st.session_state.papan[8:14]) # Koreksi index slicing
    return sisi_p1 == 0 or sisi_p2 == 0

def selesaikan_game():
    st.session_state.game_over = True
    # Tarik sisa biji ke lumbung masing-masing
    st.session_state.papan[7] += sum(st.session_state.papan[0:7])
    st.session_state.papan[15] += sum(st.session_state.papan[8:15])
    
    # Kosongkan lubang kecil
    for i in range(7): st.session_state.papan[i] = 0
    for i in range(8, 15): st.session_state.papan[i] = 0
    
    p1_score = st.session_state.papan[7]
    p2_score = st.session_state.papan[15]
    
    winner = "SERI"
    if p1_score > p2_score: winner = "PEMAIN 1 MENANG!"
    elif p2_score > p1_score: winner = "PEMAIN 2 MENANG!"
    
    st.session_state.last_move_msg = f"GAME SELESAI! {winner}"
    st.balloons()

def reset_game():
    st.session_state.clear()
    st.rerun()

# --- TAMPILAN GUI (LAYOUT) ---

st.title("CO - CONGKLAK ONLINE 🎲")
st.caption("Edisi Matematika Kelas 7 - Streamlit Version")

# Kolom Layout Utama
col_game, col_info = st.columns([3, 1])

with col_game:
    # --- LOGIKA TIMER VISUAL ---
    # Di Streamlit, timer real-time butuh trik. 
    # Kita hitung sisa waktu berdasarkan timestamp saat render.
    waktu_jalan = time.time() - st.session_state.start_time
    sisa_waktu = 5.0 - waktu_jalan
    
    if st.session_state.game_over:
        st.success(st.session_state.last_move_msg)
    else:
        # Tampilan Indikator Giliran & Waktu
        warna_bg = "#3498db" if st.session_state.giliran == 1 else "#e74c3c"
        pemain_lbl = "PEMAIN 1 (BIRU)" if st.session_state.giliran == 1 else "PEMAIN 2 (MERAH)"
        
        st.markdown(f"""
            <div class='timer-box' style='background-color: {warna_bg};'>
                {pemain_lbl}<br>
                <span style='font-size: 16px'>Batas Waktu: 5 Detik per Langkah</span>
            </div>
        """, unsafe_allow_html=True)
        
        # Peringatan Waktu
        if sisa_waktu <= 0:
            st.warning("⚠️ Waktu Habis! Klik lubang manapun untuk ganti giliran.")
        else:
            # Gunakan progress bar untuk visualisasi waktu sisa (perkiraan saat render)
            prog = max(0.0, min(1.0, sisa_waktu / 5.0))
            st.progress(prog, text=f"Estimasi Sisa Waktu: {sisa_waktu:.1f} detik")

    # --- AREA PAPAN GAME ---
    container_papan = st.container(border=True)
    with container_papan:
        
        # LOGIKA VISUALISASI ARRAY KE GRID
        # Baris Atas (Lawan / P2) - Index 14, 13, 12, 11, 10, 9, 8 (Kiri ke Kanan)
        # Baris Bawah (Kita / P1) - Index 0, 1, 2, 3, 4, 5, 6 (Kiri ke Kanan)
        # Lumbung Kiri (P2 - Index 15), Lumbung Kanan (P1 - Index 7)

        c_lumbung_kiri, c_tengah, c_lumbung_kanan = st.columns([1, 6, 1])

        # 1. LUMBUNG KIRI (P2)
        with c_lumbung_kiri:
            st.markdown(f"<div class='lumbung-box'><span class='big-font'>{st.session_state.papan[15]}</span><br>Lumbung P2</div>", unsafe_allow_html=True)

        # 2. AREA LUBANG KECIL
        with c_tengah:
            # Baris Atas (Pemain 2)
            cols_atas = st.columns(7)
            idx_atas = [14, 13, 12, 11, 10, 9, 8]
            for i, idx in enumerate(idx_atas):
                with cols_atas[i]:
                    jml = st.session_state.papan[idx]
                    # Tombol P2 hanya aktif jika giliran P2
                    disable_p2 = (st.session_state.giliran != 2) or (jml == 0) or st.session_state.game_over
                    if st.button(f"{jml}", key=f"btn_{idx}", disabled=disable_p2, type="primary" if not disable_p2 else "secondary"):
                        jalankan_logika(idx)

            st.write("") # Spacer

            # Baris Bawah (Pemain 1)
            cols_bawah = st.columns(7)
            idx_bawah = [0, 1, 2, 3, 4, 5, 6]
            for i, idx in enumerate(idx_bawah):
                with cols_bawah[i]:
                    jml = st.session_state.papan[idx]
                    # Tombol P1 hanya aktif jika giliran P1
                    disable_p1 = (st.session_state.giliran != 1) or (jml == 0) or st.session_state.game_over
                    if st.button(f"{jml}", key=f"btn_{idx}", disabled=disable_p1, type="primary" if not disable_p1 else "secondary"):
                        jalankan_logika(idx)

        # 3. LUMBUNG KANAN (P1)
        with c_lumbung_kanan:
            st.markdown(f"<div class='lumbung-box'><span class='big-font'>{st.session_state.papan[7]}</span><br>Lumbung P1</div>", unsafe_allow_html=True)

    st.button("🔄 Reset Permainan", on_click=reset_game, use_container_width=True)

with col_info:
    st.subheader("📜 Log Permainan")
    log_container = st.container(height=400)
    for log in reversed(st.session_state.logs):
        log_container.text(log)
    
    st.info("Aturan Timer: Jika kamu berpikir lebih dari 5 detik, klikmu akan dianggap 'TIMEOUT' dan giliran dilempar ke lawan.")

# Auto-refresh hack untuk timer visual (Opsional, agar bar berkurang sendiri)
# Jika tidak ingin auto-rerun berat, matikan baris di bawah ini.
if not st.session_state.game_over:
    time.sleep(1) 
    st.rerun()