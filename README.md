# Subler Beta

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)

**[English](#english) | [Русский](#русский)**

![Subler Beta Interface](docs/images/screenshot1.png)

---

<a name="english"></a>
## English

### Quick Start
1. Click the green **`Code`** button at the top of this page and select **`Download ZIP`**.
2. Extract the downloaded archive to any folder on your computer.
3. Open a terminal in the extracted folder and follow the [Installation and Build](#installation-and-build) instructions.

---

Desktop overlay application for real-time speech capture, recognition, and translation. The software operates entirely offline using local neural network models and displays subtitles on top of other windows.

### Features

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Audio Capture** | `Silero VAD` | Microphone audio capture with Voice Activity Detection (filters out silence). |
| **Speech Recognition** | `faster-whisper` | ASR using the `small` model with `int8` quantization. |
| **Translation** | `Argos Translate` | Fully offline translation. Supports RU, EN, ES. |
| **User Interface** | `PySide6` | Frameless, customizable transparent overlay. |
| **Networking** | `TCP/IP (JSON)` | P2P connection for exchanging text and translations between users. |

### Important Limitations

> **Resource Requirements:** Neural network models require significant RAM. Memory consumption during operation is approximately **1200 MB**. The CPU receives a substantial load during recognition.

> **Translation Quality:** Translation is performed by the local Argos model. Inaccuracies, literal translations, and errors in complex syntax, slang, or specific terms are possible. 

> **Networking:** Direct P2P connection over the internet (via UPnP) does not work in all networks due to ISP blocks or NAT. For a stable connection with a user from another network, the use of third-party VPN solutions (e.g., Radmin VPN, ZeroTier) is strongly recommended.

### Installation and Build
Pre-compiled binaries are not distributed in this repository. The application must be built locally.

1. Install Python 3.10+.
2. Clone the repository and navigate to the project folder.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
Run the build script:

bash
build.bat
After the script finishes, an install.bat file will appear in the dist/Subler_beta folder. Run it to copy components to AppData and create a desktop shortcut.

For detailed usage instructions, refer to the User Guide.

Architecture
audio_capture.py: Microphone capture and VAD.

asr.py: Speech recognition module.

translator.py: Translation module and UI localization.

network.py: TCP/IP JSON network module.

gui.py: PySide6 graphical interface.

main.py: Orchestrator. Inter-thread communication is handled via a file buffer (speech_buffer.txt) to prevent UI freezes.

<a name="русский"></a>

Русский

Быстрый старт (Quick Start)
Нажмите зеленую кнопку Code в верхней части этой страницы и выберите Download ZIP.

Распакуйте скачанный архив в любую папку на вашем компьютере.

Откройте терминал в распакованной папке и следуйте инструкциям в разделе Установка и сборка.


Десктопное приложение-оверлей для захвата, распознавания и перевода речи в реальном времени. Программа работает полностью офлайн, используя локальные нейросетевые модели, и позволяет выводить субтитры поверх других окон.

Функционал
Компонент	Технология	Описание
Захват звука	Silero VAD	Запись с микрофона с детектором голосовой активности (отсекает тишину).
Распознавание	faster-whisper	ASR на базе модели small с квантованием int8.
Перевод	Argos Translate	Полностью офлайн-перевод. Поддержка RU, EN, ES.
Интерфейс	PySide6	Настраиваемый прозрачный оверлей без рамок.
Сеть	TCP/IP (JSON)	P2P-подключение для обмена текстом и переводами между пользователями.
Важные ограничения
Требования к ресурсам: Нейросетевые модели требуют значительного объема ОЗУ. Потребление памяти во время работы составляет около 1200 МБ. Процессор получает существенную нагрузку во время распознавания.

Качество перевода: Перевод выполняется локальной моделью Argos. Возможны неточности, дословный перевод и ошибки в сложных конструкциях, сленге или специфических терминах.

Сетевое подключение: Прямое подключение через интернет (через проброс портов UPnP) работает не во всех сетях из-за блокировок провайдеров или NAT. Для стабильного соединения с пользователем из другой сети настоятельно рекомендуется использовать сторонние VPN-решения (Radmin VPN, ZeroTier).

Установка и сборка
Готовые бинарные файлы не распространяются в репозитории. Программу необходимо собрать локально.

1. Установите Python 3.10+.

2. Клонируйте репозиторий и перейдите в папку проекта.

3. Установите зависимости:
pip install -r requirements.txt

4. Запустите скрипт сборки:
build.bat

5. После завершения работы скрипта в папке dist/Subler_beta появится файл install.bat. Запустите его, чтобы скопировать программу в AppData и создать ярлык.

Подробное руководство по использованию смотрите в User Guide.

Архитектура проекта
audio_capture.py: Захват аудио и VAD.

asr.py: Модуль распознавания речи.

translator.py: Модуль перевода и локализация.

network.py: Сетевой модуль (TCP/IP, JSON).

gui.py: Графический интерфейс на PySide6.

main.py: Оркестратор. Передача данных между потоками реализована через файл-буфер.

Лицензия
Проект распространяется под лицензией MIT.
