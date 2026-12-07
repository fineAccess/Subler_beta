# Subler Beta

**[English](#english) | [Русский](#русский)**

---

<a name="english"></a>
## English

Desktop overlay application for real-time speech capture, recognition, and translation. The software operates entirely offline using local neural network models and displays subtitles on top of other windows.

### Features
* Microphone audio capture with Voice Activity Detection (Silero VAD).
* Speech Recognition (ASR) using `faster-whisper` (`small` model, `int8` quantization).
* Automatic language detection (RU, EN, ES) or manual source language selection.
* Offline translation based on `Argos Translate`.
* Frameless, customizable transparent overlay for subtitles.
* Manual text input for translation.
* Network mode for exchanging recognized text and translations between two users.
* Dynamic UI localization.

### Important Limitations
1. **Resource Requirements:** Neural network models require significant RAM. Memory consumption during operation is approximately 1200 MB. The CPU receives a substantial load during recognition.
2. **Translation Quality:** Translation is performed by the local Argos model. Inaccuracies, literal translations, and errors in complex syntax, slang, or specific terms are possible.
3. **Networking:** Direct P2P connection over the internet (via UPnP) does not work in all networks due to ISP blocks or NAT. For a stable connection with a user from another network, the use of third-party VPN solutions (e.g., Radmin VPN, ZeroTier) is strongly recommended.
4. **First Launch:** On the first start, the program requires internet access to download ASR models (~480 MB) and translation packages. Subsequent launches are faster.

### Installation and Build
Pre-compiled binaries are not distributed in this repository due to platform limitations. The application must be built locally.

1. Install Python 3.10+.
2. Clone the repository and navigate to the project folder.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
4. Run the build script: build.bat
5. After the script finishes, an install.bat file will appear in the dist/Subler_beta folder. Run it to copy components to AppData and create a desktop shortcut.
   For detailed usage instructions, refer to the User Guide

   Architecture
audio_capture.py: Microphone capture and VAD.

asr.py: Speech recognition module.

translator.py: Translation module and UI localization.

network.py: TCP/IP JSON network module.

gui.py: PySide6 graphical interface.

main.py: Orchestrator. Inter-thread communication is handled via a file buffer (speech_buffer.txt) to prevent UI freezes.

License
This project is licensed under the MIT License.

<a name="русский"></a>

Русский
Десктопное приложение-оверлей для захвата, распознавания и перевода речи в реальном времени. Программа работает полностью офлайн, используя локальные нейросетевые модели, и позволяет выводить субтитры поверх других окон.

Функционал
Захват звука с микрофона с использованием детектора голосовой активности (Silero VAD).

Распознавание речи (ASR) с помощью faster-whisper (модель small, квантование int8).

Автоматическое определение языка (RU, EN, ES) или принудительная установка исходного языка.

Офлайн-перевод на базе Argos Translate.

Вывод субтитров в настраиваемом прозрачном окне без рамок.

Ручной ввод текста для перевода.

Сетевой режим для обмена распознанным текстом и переводами между двумя пользователями.

Динамическая локализация интерфейса.

Важные нюансы и ограничения
Требования к ресурсам: Нейросетевые модели требуют значительного объема ОЗУ. Потребление памяти во время работы составляет около 1200 МБ. Процессор получает существенную нагрузку во время распознавания.

Качество перевода: Перевод выполняется локальной моделью Argos. Возможны неточности, дословный перевод и ошибки в сложных конструкциях, сленге или специфических терминах.

Сетевое подключение: Прямое подключение через интернет (через проброс портов UPnP) работает не во всех сетях из-за блокировок провайдеров или NAT. Для стабильного соединения с пользователем из другой сети настоятельно рекомендуется использовать сторонние VPN-решения (Radmin VPN, ZeroTier).

Первый запуск: При первом старте программе потребуется доступ в интернет для загрузки моделей распознавания речи (около 480 МБ) и языковых пакетов перевода. Последующие запуски происходят быстрее.

Установка и сборка
Готовые бинарные файлы не распространяются в репозитории. Программу необходимо собрать локально.

1. Установите Python 3.10+.

2. Клонируйте репозиторий и перейдите в папку проекта.

3. Установите зависимости:

pip install -r requirements.txt
4. Запустите скрипт сборки: build.bat
5. После завершения работы скрипта в папке dist/Subler_beta появится файл install.bat. Запустите его, чтобы скопировать программу в AppData и создать ярлык на рабочем столе.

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
