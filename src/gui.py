import sys
import html
import re
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QTextEdit, 
                               QLineEdit, QPushButton, QHBoxLayout, QLabel, 
                               QComboBox, QCheckBox, QApplication, QSlider, QSizeGrip)
from PySide6.QtCore import Qt, Signal

BASE_TRANSLATIONS = {
    "listening": "Listening:", "auto": "Auto", "russian": "Russian",
    "english": "English", "spanish": "Spanish", "translate": "Translate:",
    "network": "Network:", "single": "Single", "create_room": "Create room",
    "connect": "Connect", "host_ip_placeholder": "Host IP", "start": "Start",
    "single_mode": "Single mode", "your_ip": "Your IP:",
    "bg": "Background:", "size": "Size:", "font": "Font:", "color": "Color:",
    "white": "White", "black": "Black", "red": "Red", "blue": "Blue",
    "yellow": "Yellow", "green": "Green",
    "highlight_placeholder": "Highlight word...", "enter_text": "Enter text...",
    "search": "Search:", "peer": "[Peer]", "ui_lang": "UI Lang:",
    "net_single": "Single mode", "net_waiting": "Waiting for player...",
    "net_connected": "Connected: {0}", "net_joined": "In network: {0}",
    "net_error": "Error: {0}",
    "net_connecting": "Connecting...",
    "nickname": "Nick:", "default_nick": "Player", "me": "[Me]"
}

MANUAL_TRANSLATIONS = {
    "ru": {
        "listening": "Слушаем:", "auto": "Авто", "russian": "Русский",
        "english": "English", "spanish": "Español", "translate": "Перевод:",
        "network": "Сеть:", "single": "Одиночный", "create_room": "Создать комнату",
        "connect": "Подключиться", "host_ip_placeholder": "IP хоста", "start": "Старт",
        "single_mode": "Одиночный режим", "your_ip": "Ваш IP:",
        "bg": "Фон:", "size": "Размер:", "font": "Шрифт:", "color": "Цвет:",
        "white": "Белый", "black": "Черный", "red": "Красный", "blue": "Синий",
        "yellow": "Желтый", "green": "Зеленый",
        "highlight_placeholder": "Подсветить слово...", "enter_text": "Введите текст...",
        "search": "Поиск:", "peer": "[Собеседник]", "ui_lang": "Язык:",
        "net_single": "Одиночный режим", "net_waiting": "Ожидание игрока...",
        "net_connected": "Подключен: {0}", "net_joined": "В сети: {0}",
        "net_error": "Ошибка: {0}",
        "net_connecting": "Подключение...",
        "nickname": "Имя:", "default_nick": "Игрок", "me": "[Я]"
    }
}

class SublerWindow(QMainWindow):
    manual_translate_requested = Signal(str)
    settings_changed = Signal()
    
    network_request = Signal(str, str)
    # Сигнал теперь принимает: (отправитель, никнейм, язык, текст, переводы)
    incoming_message = Signal(str, str, str, str, dict) 
    network_status_signal = Signal(object)
    
    ui_translation_requested = Signal(str)
    ui_translation_ready = Signal(dict, str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Subler beta Overlay")
        self.resize(780, 520)
        
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self._old_pos = None
        self.history = []
        
        self.ui_lang = "en"
        self.current_translations = BASE_TRANSLATIONS.copy()
        self._net_status = ("single",)
        self._host_ip = ""
        
        self.incoming_message.connect(self.append_text)
        self.network_status_signal.connect(self.update_net_status)
        self.ui_translation_ready.connect(self.apply_new_translations)

        self.central_widget = QWidget(self)
        self.setCentralWidget(self.central_widget)
        self.central_widget.setObjectName("central")
        
        layout = QVBoxLayout(self.central_widget)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)

        # ── РЯД 1: ЯЗЫКИ И НИКНЕЙМ ──
        top_panel = QHBoxLayout()
        
        # Поле для никнейма
        self.lbl_nick = QLabel(self.t("nickname"))
        self.input_nick = QLineEdit(self.t("default_nick"))
        self.input_nick.setFixedWidth(80)
        self.input_nick.setStyleSheet("background-color: #333; color: #fff; border: 1px solid #555; padding: 2px; border-radius: 3px;")
        
        self.lbl_src = QLabel(self.t("listening"))
        self.combo_src = QComboBox()
        self.combo_src.addItems([self.t("auto"), self.t("russian"), self.t("english"), self.t("spanish")])
        self.combo_src.currentIndexChanged.connect(self.settings_changed.emit)
        
        self.lbl_tgt = QLabel(self.t("translate"))
        self.chk_ru = QCheckBox("RU")
        self.chk_en = QCheckBox("EN")
        self.chk_es = QCheckBox("ES")
        self.chk_ru.setChecked(True)
        self.chk_en.setChecked(True)
        self.chk_es.setChecked(True)

        self.btn_close = QPushButton("✕")
        self.btn_close.setObjectName("close_btn")
        self.btn_close.setFixedSize(24, 24)
        self.btn_close.clicked.connect(self.close)
        
        top_panel.addWidget(self.lbl_nick)
        top_panel.addWidget(self.input_nick)
        top_panel.addSpacing(10)
        top_panel.addWidget(self.lbl_src)
        top_panel.addWidget(self.combo_src)
        top_panel.addSpacing(10)
        top_panel.addWidget(self.lbl_tgt)
        top_panel.addWidget(self.chk_ru)
        top_panel.addWidget(self.chk_en)
        top_panel.addWidget(self.chk_es)
        top_panel.addStretch()
        top_panel.addWidget(self.btn_close)
        layout.addLayout(top_panel)

        # ── РЯД 2: СЕТЬ ──
        net_panel = QHBoxLayout()
        self.lbl_net = QLabel(self.t("network"))
        self.combo_net = QComboBox()
        self.combo_net.addItems([self.t("single"), self.t("create_room"), self.t("connect")])
        self.combo_net.currentIndexChanged.connect(self.on_net_mode_changed)
        
        self.input_ip = QLineEdit()
        self.input_ip.setPlaceholderText(self.t("host_ip_placeholder"))
        self.input_ip.setFixedWidth(100)
        self.input_ip.setVisible(False)
        
        self.btn_net_start = QPushButton(self.t("start"))
        self.btn_net_start.setObjectName("send_btn")
        self.btn_net_start.setFixedWidth(60)
        self.btn_net_start.clicked.connect(self.on_net_start)
        
        self.lbl_net_status = QLabel(self.t("single_mode"))
        
        self.lbl_host_ip = QLabel("")
        self.lbl_host_ip.setMinimumWidth(180) # <--- Добавлена строка
        self.lbl_host_ip.setStyleSheet("color: #e5c07b; font-weight: bold; background: transparent; font-size: 12px;")
        self.lbl_host_ip.setTextInteractionFlags(Qt.TextSelectableByMouse)
        
        net_panel.addWidget(self.lbl_net)
        net_panel.addWidget(self.combo_net)
        net_panel.addWidget(self.input_ip)
        net_panel.addWidget(self.btn_net_start)
        net_panel.addWidget(self.lbl_net_status)
        net_panel.addSpacing(10)
        net_panel.addWidget(self.lbl_host_ip)
        net_panel.addStretch()
        layout.addLayout(net_panel)

        # ── РЯД 3: НАСТРОЙКИ ──
        slider_panel = QHBoxLayout()
        self.lbl_ui_lang = QLabel(self.t("ui_lang"))
        self.combo_ui_lang = QComboBox()
        self.ui_languages = [("English", "en"), ("Русский", "ru"), ("Español", "es"), 
                             ("Français", "fr"), ("Deutsch", "de"), ("Português", "pt"), 
                             ("中文", "zh"), ("日本語", "ja")]
        self.combo_ui_lang.addItems([lang[0] for lang in self.ui_languages])
        self.combo_ui_lang.setStyleSheet("background-color: #333; color: #fff; padding: 2px; border-radius: 3px;")
        self.combo_ui_lang.currentIndexChanged.connect(self.on_ui_lang_changed)

        self.lbl_bg = QLabel(self.t("bg"))
        self.slider_opacity = QSlider(Qt.Horizontal)
        self.slider_opacity.setRange(0, 100)
        self.slider_opacity.setValue(85)
        self.slider_opacity.setFixedWidth(40)
        self.slider_opacity.valueChanged.connect(self.apply_styles)

        self.lbl_font = QLabel(self.t("font"))
        self.slider_font = QSlider(Qt.Horizontal)
        self.slider_font.setRange(10, 36)
        self.slider_font.setValue(14)
        self.slider_font.setFixedWidth(40)
        self.slider_font.valueChanged.connect(self.apply_styles)

        self.lbl_size = QLabel(self.t("size"))
        self.slider_win_size = QSlider(Qt.Horizontal)
        self.slider_win_size.setRange(300, 1200)
        self.slider_win_size.setValue(780)
        self.slider_win_size.setFixedWidth(40)
        self.slider_win_size.valueChanged.connect(self.change_window_size)

        self.lbl_color = QLabel(self.t("color"))
        self.combo_color = QComboBox()
        self.combo_color.addItems([self.t("white"), self.t("black"), self.t("red"), 
                                   self.t("blue"), self.t("yellow"), self.t("green")])
        self.combo_color.currentIndexChanged.connect(self.apply_styles)

        for w in [self.lbl_ui_lang, self.combo_ui_lang, self.lbl_bg, self.slider_opacity, 
                  self.lbl_font, self.slider_font, self.lbl_size, self.slider_win_size, 
                  self.lbl_color, self.combo_color]:
            slider_panel.addWidget(w)
            slider_panel.addSpacing(2)
        slider_panel.addStretch()
        layout.addLayout(slider_panel)

        # ── РЯД 4: ОКНО ВЫВОДА ──
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        layout.addWidget(self.chat_display)

        # ── РЯД 5: ВВОД ──
        bottom_panel = QHBoxLayout()
        self.lbl_search = QLabel(self.t("search"))
        self.input_highlight = QLineEdit()
        self.input_highlight.setPlaceholderText(self.t("highlight_placeholder"))
        self.input_highlight.setFixedWidth(120)
        self.input_highlight.textChanged.connect(self.re_render_history)
        
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText(self.t("enter_text"))
        self.input_field.returnPressed.connect(self.on_input_submit)
        
        self.btn_send = QPushButton("→")
        self.btn_send.setObjectName("send_btn")
        self.btn_send.setFixedSize(28, 28)
        self.btn_send.clicked.connect(self.on_input_submit)
        
        size_grip = QSizeGrip(self)
        size_grip.setStyleSheet("background: transparent; width: 15px; height: 15px;")
        
        bottom_panel.addWidget(self.lbl_search)
        bottom_panel.addWidget(self.input_highlight)
        bottom_panel.addSpacing(10)
        bottom_panel.addWidget(self.input_field)
        bottom_panel.addWidget(self.btn_send)
        bottom_panel.addWidget(size_grip, 0, Qt.AlignBottom | Qt.AlignRight)
        layout.addLayout(bottom_panel)

        self.apply_styles()

    # ── ЛОКАЛИЗАЦИЯ ──
    def t(self, key, *args):
        text = self.current_translations.get(key, BASE_TRANSLATIONS.get(key, key))
        if args:
            text = text.format(*args)
        return text

    def on_ui_lang_changed(self, idx):
        lang_code = self.ui_languages[idx][1]
        if lang_code == "en":
            self.apply_new_translations(BASE_TRANSLATIONS, "en")
        elif lang_code in MANUAL_TRANSLATIONS:
            self.apply_new_translations(MANUAL_TRANSLATIONS[lang_code], lang_code)
        else:
            self.lbl_ui_lang.setText("Translating...")
            self.ui_translation_requested.emit(lang_code)

    def apply_new_translations(self, translations, lang_code):
        self.current_translations = translations
        self.ui_lang = lang_code
        self.retranslate()

    def retranslate(self):
        src_idx = max(self.combo_src.currentIndex(), 0)
        net_idx = max(self.combo_net.currentIndex(), 0)
        color_idx = max(self.combo_color.currentIndex(), 0)
        
        self.combo_src.blockSignals(True)
        self.combo_net.blockSignals(True)
        self.combo_color.blockSignals(True)
        try:
            self.lbl_nick.setText(self.t("nickname"))
            # Если никнейм был дефолтным, меняем на локализованный. Если пользователь ввел свой — не трогаем.
            if self.input_nick.text() in [MANUAL_TRANSLATIONS["ru"]["default_nick"], BASE_TRANSLATIONS["default_nick"]]:
                self.input_nick.setText(self.t("default_nick"))

            self.lbl_src.setText(self.t("listening"))
            self.lbl_tgt.setText(self.t("translate"))
            self.lbl_net.setText(self.t("network"))
            self.lbl_bg.setText(self.t("bg"))
            self.lbl_size.setText(self.t("size"))
            self.lbl_font.setText(self.t("font"))
            self.lbl_color.setText(self.t("color"))
            self.lbl_search.setText(self.t("search"))
            self.lbl_ui_lang.setText(self.t("ui_lang"))
            self.btn_net_start.setText(self.t("start"))
            
            self.input_ip.setPlaceholderText(self.t("host_ip_placeholder"))
            self.input_highlight.setPlaceholderText(self.t("highlight_placeholder"))
            self.input_field.setPlaceholderText(self.t("enter_text"))
            
            self.combo_src.clear()
            self.combo_src.addItems([self.t("auto"), self.t("russian"), self.t("english"), self.t("spanish")])
            self.combo_src.setCurrentIndex(src_idx)
            
            self.combo_net.clear()
            self.combo_net.addItems([self.t("single"), self.t("create_room"), self.t("connect")])
            self.combo_net.setCurrentIndex(net_idx)
            
            self.combo_color.clear()
            self.combo_color.addItems([self.t("white"), self.t("black"), self.t("red"),
                                       self.t("blue"), self.t("yellow"), self.t("green")])
            self.combo_color.setCurrentIndex(color_idx)
            
            self.re_render_history()
            self.update_net_status(self._net_status)
            self.set_host_ip(self._host_ip)
        finally:
            self.combo_src.blockSignals(False)
            self.combo_net.blockSignals(False)
            self.combo_color.blockSignals(False)

    # ── ОСТАЛЬНАЯ ЛОГИКА ──
    def get_nickname(self):
        """Возвращает текущий никнейм или 'Player', если пусто"""
        nick = self.input_nick.text().strip()
        return nick if nick else self.t("default_nick")

    def on_net_mode_changed(self):
        self.input_ip.setVisible(self.combo_net.currentIndex() == 2)

    def on_net_start(self):
        idx = self.combo_net.currentIndex()
        
        # Меняем статус сразу, чтобы было видно, что процесс пошел
        self.lbl_net_status.setText(self.t("net_connecting"))
        self.lbl_net_status.setStyleSheet("color: #e5c07b; font-weight: bold;") # Желтый цвет во время подключения
        self.btn_net_start.setEnabled(False) # Блокируем кнопку

        if idx == 0:
            self.network_request.emit("disconnect", "")
        elif idx == 1:
            self.network_request.emit("host", "")
        elif idx == 2:
            ip = self.input_ip.text().strip()
            if ip:
                self.network_request.emit("join", ip)
            else:
                self.update_net_status(("error", "IP is empty"))

    def update_net_status(self, status):
        self._net_status = status
        self.btn_net_start.setEnabled(True) # Разблокируем кнопку
        self.lbl_net_status.setStyleSheet("color: #aaa; font-weight: bold;") # Возвращаем обычный цвет
        
        if isinstance(status, tuple):
            key = f"net_{status[0]}"
            args = status[1:]
            self.lbl_net_status.setText(self.t(key, *args))
        else:
            self.lbl_net_status.setText(str(status))

    def set_host_ip(self, ip):
        self._host_ip = ip
        if ip:
            self.lbl_host_ip.setText(f"{self.t('your_ip')} {ip}")
        else:
            self.lbl_host_ip.setText("")

    def get_text_color(self):
        return {0: "#ffffff", 1: "#000000", 2: "#ff5555", 3: "#569cd6",
                4: "#f1fa8c", 5: "#50fa7b"}.get(self.combo_color.currentIndex(), "#ffffff")

    def apply_styles(self):
        alpha = int(self.slider_opacity.value() * 2.55)
        font_size = self.slider_font.value()
        text_color = self.get_text_color()

        dynamic_css = f"""
            QWidget#central {{ background-color: rgba(30, 30, 30, {alpha}); border-radius: 10px; border: 1px solid rgba(100, 100, 100, {alpha}); }}
            QLabel {{ color: #aaa; font-weight: bold; background: transparent; }}
            QComboBox {{ background-color: rgba(51, 51, 51, {alpha}); color: #fff; padding: 2px; border-radius: 3px; border: none; }}
            QCheckBox {{ color: #fff; font-weight: bold; background: transparent; }}
            QLineEdit {{ background-color: rgba(34, 34, 34, {alpha}); color: #fff; border: 1px solid rgba(68, 68, 68, {alpha}); padding: 5px; border-radius: 4px; }}
            QPushButton#close_btn {{ background-color: rgba(196, 43, 28, {alpha}); color: white; border-radius: 4px; font-weight: bold; border: none; }}
            QPushButton#send_btn {{ background-color: rgba(14, 99, 156, {alpha}); color: white; border-radius: 4px; border: none; font-weight: bold; }}
            QPushButton#close_btn:hover {{ background-color: rgba(196, 43, 28, 255); }}
            QPushButton#send_btn:hover {{ background-color: rgba(14, 99, 156, 255); }}
            QTextEdit {{ background: transparent; color: {text_color}; border: none; font-family: Consolas, 'Courier New', monospace; font-size: {font_size}px; padding: 5px; }}
        """
        self.central_widget.setStyleSheet(dynamic_css)
        self.re_render_history()

    def change_window_size(self, width):
        self.resize(width, int(width * 0.64))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.slider_win_size.value() != self.width():
            self.slider_win_size.blockSignals(True)
            self.slider_win_size.setValue(self.width())
            self.slider_win_size.blockSignals(False)

    def get_forced_source_lang(self):
        return {0: None, 1: "ru", 2: "en", 3: "es"}[self.combo_src.currentIndex()]

    def get_target_languages(self):
        targets = []
        if self.chk_ru.isChecked(): targets.append("ru")
        if self.chk_en.isChecked(): targets.append("en")
        if self.chk_es.isChecked(): targets.append("es")
        return targets

    def on_input_submit(self):
        text = self.input_field.text().strip()
        if text:
            self.input_field.clear()
            self.manual_translate_requested.emit(text)

    def highlight_text(self, text):
        word = self.input_highlight.text().strip()
        if not text or not word: return html.escape(text)
        safe_text = html.escape(text)
        pattern = re.compile(re.escape(html.escape(word)), re.IGNORECASE)
        return pattern.sub(lambda m: f"<span style='background-color: #e5c07b; color: #000000; font-weight: bold;'>{m.group(0)}</span>", safe_text)

    def append_text(self, sender, nickname, original_lang, original_text, translations):
        self.history.append((sender, nickname, original_lang, original_text, translations))
        self.re_render_history()

    def re_render_history(self):
        self.chat_display.clear()
        for sender, nickname, original_lang, original_text, translations in self.history:
            highlighted_original = self.highlight_text(original_text)
            
            # Форматируем никнейм. Свой никнейм делаем зеленоватым, чужие — желтоватыми.
            if sender == "me":
                nick_html = f"<span style='color: #98c379; font-weight:bold;'>{self.t('me')} {nickname}</span>"
            else:
                nick_html = f"<span style='color: #e5c07b; font-weight:bold;'>[{nickname}]</span>"
            
            if not translations:
                html_content = f"<div style='margin-bottom: 5px;'>{nick_html} <span style='color: #aaa;'>[{original_lang.upper()}]</span> {highlighted_original}</div>"
            else:
                html_content = f"<div style='margin-bottom: 12px;'>"
                html_content += f"{nick_html} <span style='color: #6a9955;'>[{original_lang.upper()}]</span> <b>{highlighted_original}</b><br>"
                for lang, trans in translations.items():
                    highlighted_trans = self.highlight_text(trans)
                    html_content += f"<span style='color: #569cd6;'>&nbsp;&nbsp;&nbsp;&nbsp;→ [{lang.upper()}]</span> {highlighted_trans}<br>"
                html_content += "</div>"
            self.chat_display.append(html_content)
            
        scrollbar = self.chat_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            if not isinstance(self.childAt(event.position().toPoint()), (QSlider, QComboBox, QCheckBox, QPushButton, QLineEdit)):
                self._old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event):
        if self._old_pos:
            delta = event.globalPosition().toPoint() - self._old_pos
            self.move(self.pos() + delta)
            self._old_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event):
        self._old_pos = None


    def closeEvent(self, event):
        """Перехватываем нажатие на крестик"""
        # Даем сигнал главному потоку, что мы закрываемся
        QApplication.instance().quit()
        # Принимаем событие закрытия
        event.accept()