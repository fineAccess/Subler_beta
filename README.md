# Subler Beta

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows-lightgrey)

**[English](#english) | [Русский](#русский)**

![Subler Beta Interface](docs/images/screenshot1.png)

---

<a name="english"></a>
## English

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
