import asyncio
import websockets
import pydirectinput  # Emulator tombol khusus Game DirectX/Simulator
import threading
import time

# STATUS HORN
horn_active = False

# Konfigurasi keamanan pydirectinput agar tidak freeze
pydirectinput.FAILSAFE = False

# LOOP UNTUK MENAHAN TOMBOL N DENGAN JEDA REPEAT
def horn_loop():
    global horn_active

    durasi_3_menit = 180  # Waktu klakson menyala (3 menit = 180 detik)
    jeda_istirahat = 5    # Waktu jeda sebelum klakson mulai lagi (5 detik)

    print("[SISTEM] Perintah dari web aktif. Memulai mode loop otomatis...")

    # Loop utama ini akan terus berputar selama status di Web adalah ON (horn_active = True)
    while horn_active:
        print("[SISTEM] -> Klakson Menyala (Durasi: 3 Menit)")
        start_time = time.time()
        
        # 1. Proses menahan tombol N selama 3 menit
        while horn_active and (time.time() - start_time < durasi_3_menit):
            pydirectinput.keyDown('n')
            time.sleep(0.05)
        
        # 2. Lepas tombol setelah 3 menit habis
        pydirectinput.keyUp('n')
        
        # 3. Proses jeda istirahat sebelum mengulang kembali
        if horn_active:  # Pastikan belum diklik OFF di web saat masuk waktu jeda
            print(f"[SISTEM] -> Selesai. Istirahat/Jeda selama {jeda_istirahat} detik sebelum mulai lagi...")
            
            # Melakukan sleep kecil dalam loop agar script tetap responsif jika mendadak diklik OFF lewat web
            for _ in range(int(jeda_istirahat * 10)):
                if not horn_active:
                    break
                time.sleep(0.1)

    # Keluar dari loop utama jika di-OFF kan dari web
    pydirectinput.keyUp('n')
    print("[SISTEM] Mode loop otomatis dinonaktifkan. HORN OFF")


# WEBSOCKET HANDLER (Mendengarkan Perintah dari Web)
async def handler(websocket):
    global horn_active

    async for message in websocket:
        print("Menerima Sinyal Web:", message)

        # KETIKA KAMU KLIK DI WEB
        if message == "TOGGLE_N" or message == "ON":

            # JIKA STATUS SEDANG MATI -> JADI OTOMATIS NYALA
            if not horn_active:
                horn_active = True

                # Jalankan fungsi loop di thread terpisah
                threading.Thread(
                    target=horn_loop,
                    daemon=True
                ).start()

                print("-> RESPONS WEB: HORN LOOP LANGSUNG ON")

            # JIKA DIKLIK LAGI SAAT NYALA -> JADI OFF (Mematikan mode loop kapan saja)
            else:
                horn_active = False
                pydirectinput.keyUp('n')
                print("-> RESPONS WEB: HORN LOOP OFF (Dimatikan Manual)")
                
        # JIKA WEB KAMU SPESIFIK MENGIRIM PESAN "OFF"
        elif message == "OFF":
            horn_active = False
            pydirectinput.keyUp('n')
            print("-> RESPONS WEB: HORN LOOP OFF")


# MAIN SERVER
async def main():
    # PERBAIKAN: Ganti "localhost" menjadi "0.0.0.0" agar HP bisa masuk via Wi-Fi
    async with websockets.serve(handler, "0.0.0.0", 8765):
        print("=========================================")
        print("   ETS2 TELOLET CONNECTOR (WI-FI READY)  ")
        print("   ws://localhost:8765                   ")
        print("=========================================")
        await asyncio.Future()
        await asyncio.Future()


# START
try:
    asyncio.run(main())

except KeyboardInterrupt:
    horn_active = False
    pydirectinput.keyUp('n')
    print("STOPPED")