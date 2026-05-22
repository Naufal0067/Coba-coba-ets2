import asyncio
import websockets
import pydirectinput  # Emulator tombol khusus Game/Simulator
import threading
import time

# STATUS HORN
horn_active = False

# Konfigurasi keamanan pydirectinput agar tidak freeze
pydirectinput.FAILSAFE = False
pydirectinput.PAUSE = 0

# LOOP UNTUK MENAHAN TOMBOL N DENGAN JEDA REPEAT
def horn_loop():
    global horn_active

    durasi_5_menit = 300  # 5 menit = 300 detik
    jeda_istirahat = 5    # Waktu jeda sebelum klakson mulai lagi (5 detik)

    print("[SISTEM] Perintah dari web aktif. Memulai mode loop otomatis...")

    # Loop utama ini akan terus berputar selama status di Web adalah ON
    while horn_active:
        print("[SISTEM] -> Klakson Menyala (Durasi: 5 Menit)")
        start_time = time.time()
        
        # 1. Proses menahan tombol N selama 5 menit
        while horn_active and (time.time() - start_time < durasi_5_menit):
            pydirectinput.keyDown('n')
            time.sleep(0.05) # Delay kecil agar tidak membebani CPU
        
        # 2. Lepas tombol setelah 5 menit habis
        pydirectinput.keyUp('n')
        
        # 3. Proses jeda istirahat sebelum mengulang kembali
        if horn_active: 
            print(f"[SISTEM] -> Selesai. Istirahat selama {jeda_istirahat} detik...")
            
            # Loop jeda agar tetap responsif jika tombol OFF diklik di web saat istirahat
            for _ in range(int(jeda_istirahat * 10)):
                if not horn_active:
                    break
                time.sleep(0.1)

    # Keluar dari loop utama jika di-OFF kan dari web
    pydirectinput.keyUp('n')
    print("[SISTEM] Mode loop otomatis dinonaktifkan. HORN OFF")


# WEBSOCKET HANDLER
async def handler(websocket):
    global horn_active

    async for message in websocket:
        print("Menerima Sinyal Web:", message)

        if message == "TOGGLE_N" or message == "ON":
            if not horn_active:
                horn_active = True
                threading.Thread(target=horn_loop, daemon=True).start()
                print("-> RESPONS WEB: HORN LOOP LANGSUNG ON")
            else:
                horn_active = False
                pydirectinput.keyUp('n')
                print("-> RESPONS WEB: HORN LOOP OFF (Dimatikan Manual)")
                
        elif message == "OFF":
            horn_active = False
            pydirectinput.keyUp('n')
            print("-> RESPONS WEB: HORN LOOP OFF")


# MAIN SERVER
async def main():
    async with websockets.serve(handler, "0.0.0.0", 8765):
        print("=========================================")
        print("  ETS2 TELOLET CONNECTOR (5 MENIT MODE)  ")
        print("  Server: ws://0.0.0.0:8765              ")
        print("=========================================")
        await asyncio.Future()


# START
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        horn_active = False
        pydirectinput.keyUp('n')
        print("STOPPED")