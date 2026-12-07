import os
import queue
import threading
import sys
import socket
import urllib.request
import miniupnpc
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer

from audio_capture import AudioCapture
from asr import ASR
from translator import Translator
from gui import SublerWindow, BASE_TRANSLATIONS
from network import NetworkClient

BUFFER_FILE = "speech_buffer.txt"

def get_local_ip():
    """Возвращает локальный IP (для игры по Wi-Fi или через VPN)"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def try_upnp_forward(port=5555):
    """Пытается открыть порт на роутере через UPnP. Возвращает внешний IP или None"""
    try:
        # Инициализация UPnP
        upnp = miniupnpc.UPnP()
        upnp.discoverdelay = 200
        upnp.discover()
        upnp.selectigd()
        
        # Добавляем правило: внешний порт 5555 -> локальный порт 5555
        # lanaddr — это локальный IP нашего ПК
        upnp.addportmapping(port, 'TCP', upnp.lanaddr, port, 'Subler_beta App', '')
        
        # Получаем внешний IP
        external_ip = upnp.externalipaddress()
        
        # Если вернулся 0.0.0.0, значит роутер не дал внешний IP (например, CGNAT)
        if external_ip and external_ip != "0.0.0.0":
            return external_ip
        return None
    except Exception as e:
        print(f"[UPnP] Ошибка или роутер не поддерживает UPnP: {e}")
        return None

print("Загрузка ASR-модели (faster-whisper)...")
asr = ASR(model_size="small", device="cpu", compute_type="int8")

print("Загрузка модуля перевода (Argos)...")
translator = Translator()

audio_queue = queue.Queue(maxsize=10)
app = QApplication(sys.argv)
window = SublerWindow()
window.show()

audio_capture = AudioCapture(on_utterance=lambda x: audio_queue.put_nowait(x) if not audio_queue.full() else None)

# ── Логика перевода ──
def translate_selected(text: str, source_lang: str) -> dict:
    targets = window.get_target_languages()
    translations = {}
    for target in targets:
        if target != source_lang:
            translations[target] = translator.translate(text, source_lang, target)
    return translations

def handle_manual_input(text):
    lang = translator.detect_lang(text)
    translations = translate_selected(text, lang)
    my_nick = window.get_nickname()
    window.append_text("me", my_nick, lang, text, translations)
    net.send({"nick": my_nick, "lang": lang, "text": text})

window.manual_translate_requested.connect(handle_manual_input)

# ── Логика Сети ──
def on_message_received(msg):
    peer_nick = msg.get("nick", "Peer")
    lang = msg.get("lang", "en")
    text = msg.get("text", "")
    translations = translate_selected(text, lang)
    window.incoming_message.emit("peer", peer_nick, lang, text, translations)

def on_net_status(status):
    window.network_status_signal.emit(status)

net = NetworkClient(on_message=on_message_received, on_status=on_net_status)

def handle_network_request(mode, ip):
    if mode == "disconnect":
        net.disconnect()
        window.set_host_ip("")
    elif mode == "host":
        # 1. Сначала пробуем UPnP (проброс портов)
        print("[NET] Попытка проброса портов (UPnP)...")
        ext_ip = try_upnp_forward(5555)
        
        if ext_ip:
            print(f"[NET] Успех, Внешний IP: {ext_ip}")
            window.set_host_ip(f"Public IP: {ext_ip}")
        else:
            # 2. Если не вышло — показываем локальный IP и предупреждаем
            local_ip = get_local_ip()
            print(f"[NET] UPnP не сработал. Локальный IP: {local_ip}")
            window.set_host_ip(f"Local IP: {local_ip} (Use VPN)")
            
        net.start_server(5555)
    elif mode == "join":
        window.set_host_ip("")
        net.connect(ip, 5555)

window.network_request.connect(handle_network_request)

# ── Перевод интерфейса ──
def handle_ui_translation_request(target_lang):
    translated_dict = translator.translate_ui_dict(BASE_TRANSLATIONS, target_lang)
    window.ui_translation_ready.emit(translated_dict, target_lang)

window.ui_translation_requested.connect(handle_ui_translation_request)

# ── Фоновые потоки ASR ──
def asr_worker():
    while True:
        try:
            audio_np = audio_queue.get(timeout=1)
        except queue.Empty:
            continue
            
        forced_lang = window.get_forced_source_lang()
        text, detected_lang = asr.transcribe(audio_np, forced_lang=forced_lang)
        
        if text:
            temp_file = BUFFER_FILE + ".tmp"
            try:
                with open(temp_file, "w", encoding="utf-8") as f:
                    f.write(f"{detected_lang}|{text}")
                os.replace(temp_file, BUFFER_FILE)
            except Exception:
                pass
        audio_queue.task_done()

# ── Таймер ──
def check_buffer():
    if os.path.exists(BUFFER_FILE):
        try:
            with open(BUFFER_FILE, "r", encoding="utf-8") as f:
                content = f.read()
            
            if content:
                with open(BUFFER_FILE, "w", encoding="utf-8") as f:
                    f.write("")
                
                lang, text = content.split("|", 1)
                translations = translate_selected(text, lang)
                my_nick = window.get_nickname()
                
                window.append_text("me", my_nick, lang, text, translations)
                net.send({"nick": my_nick, "lang": lang, "text": text})
        except Exception:
            pass

timer = QTimer()
timer.timeout.connect(check_buffer)
timer.start(50)

def cleanup():
    print("\n[SYSTEM] Завершение работы...")
    
    # 1. Останавливаем таймер и аудио
    timer.stop()
    audio_capture.stop()
    net.disconnect()
    
    # 2. Удаляем файлы
    for file in [BUFFER_FILE, BUFFER_FILE + ".tmp"]:
        if os.path.exists(file):
            try:
                os.remove(file)
            except Exception:
                pass
                
    print("[SYSTEM] Буферы очищены. Выход.")
    
    # Это гарантированно убьет все фоновые потоки (Torch, PortAudio, Whisper)
    os._exit(0) 

app.aboutToQuit.connect(cleanup)

threading.Thread(target=asr_worker, daemon=True).start()
threading.Thread(target=audio_capture.run, daemon=True).start()

print("--- ПРОГРАММА ЗАПУЩЕНА. ---")

sys.exit(app.exec())