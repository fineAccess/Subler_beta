import socket
import threading
import json

class NetworkClient:
    def __init__(self, on_message, on_status):
        self.on_message = on_message
        self.on_status = on_status
        self.sock = None
        self.conn = None
        self.running = False
        self.thread = None

    def start_server(self, port=5555):
        self.disconnect()
        self.running = True
        self.thread = threading.Thread(target=self._server_loop, args=(port,), daemon=True)
        self.thread.start()

    def connect(self, ip, port=5555):
        self.disconnect()
        self.running = True
        self.thread = threading.Thread(target=self._client_loop, args=(ip, port), daemon=True)
        self.thread.start()

    def _server_loop(self, port):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.sock.bind(("0.0.0.0", port))
            self.sock.listen(1)
            
            # Отправляем кортеж для перевода
            self.on_status(("waiting",)) 
            
            self.conn, addr = self.sock.accept()
            
            # Отправляем кортеж с IP-адресом
            self.on_status(("connected", addr[0]))
            self._read_loop()
        except Exception as e:
            if self.running: 
                self.on_status(("error", str(e)))
            self.disconnect()

    def _client_loop(self, ip, port):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(5.0)  # Таймаут 5 секунд
            self.sock.connect((ip, port))
            self.sock.settimeout(None) # Сбрасываем после подключения
            
            self.conn = self.sock
            self.on_status(("joined", ip)) # Кортеж для перевода
            self._read_loop()
        except Exception as e:
            if self.running: 
                if isinstance(e, socket.timeout):
                    self.on_status(("error", "Timeout (5s)"))
                else:
                    self.on_status(("error", str(e)))
            self.disconnect()

    def _read_loop(self):
        buffer = ""
        while self.running and self.conn:
            try:
                data = self.conn.recv(4096)
                if not data: break
                buffer += data.decode('utf-8')
                while '\n' in buffer:
                    line, buffer = buffer.split('\n', 1)
                    if line.strip():
                        msg = json.loads(line)
                        self.on_message(msg)
            except Exception:
                break
        self.disconnect()

    def send(self, msg_dict):
        if self.conn and self.running:
            try:
                self.conn.sendall((json.dumps(msg_dict) + '\n').encode('utf-8'))
            except Exception:
                self.disconnect()

    def disconnect(self):
        self.running = False
        if self.conn:
            try: self.conn.close()
            except: pass
            self.conn = None
        if self.sock:
            try: self.sock.close()
            except: pass
            self.sock = None
        
        # Отправляем код одиночного режима
        self.on_status(("single",))