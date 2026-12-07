```markdown
# Руководство пользователя / User Guide

**[English](#english-guide) | [Русский](#русское-руководство)**

---

<a name="english-guide"></a>
## English Guide

### Interface Overview
1. **Nick**: Your display name in the chat.
2. **Listening**: Select the source language. "Auto" lets the model detect it, but setting it manually (e.g., Russian) significantly improves accuracy and reduces CPU load.
3. **Translate**: Check the languages you want to translate into.
4. **Network**: 
   * `Single` - Offline local mode.
   * `Create room` - Acts as a host. Click `Start` and share your IP.
   * `Connect` - Join a friend. Enter their IP and click `Start`.
5. **UI Lang**: Changes the interface language. Some languages are translated automatically by the built-in AI.
6. **Sliders**: Adjust background opacity, window size, and font size.
7. **Search**: Enter a word to highlight it in yellow across the entire chat history.
8. **Chat Area**: Displays original speech and translations.

### How to connect with a friend
Direct connection via the internet often fails due to NAT. The most reliable method is using a virtual local network.
1. Both users install a free VPN like **Radmin VPN** or **ZeroTier**.
2. One user creates a network, the other joins it.
3. The host user selects `Create room` in the app and clicks `Start`. (Ignore the IP shown in the app).
4. The host checks their virtual IP in Radmin VPN (usually starts with `26.x.x.x`).
5. The second user selects `Connect`, enters the host's virtual IP, and clicks `Start`.

### Troubleshooting
* **The process remains in Task Manager after closing:** Wait a few seconds. If it persists, terminate the Python/Subler_beta process manually.
* **High RAM usage:** This is expected due to the neural networks (approx 1.2 GB).
* **Permission Error on first launch:** Ensure the application has rights to write to `AppData`.

---

<a name="русское-руководство"></a>
## Русское руководство

### Обзор интерфейса
1. **Имя (Nick)**: Ваш никнейм, который будет отображаться в чате перед сообщениями.
2. **Слушаем (Listening)**: Выбор исходного языка. Режим "Авто" пытается определить язык сам, но ручная установка (например, "Русский") значительно повышает точность распознавания и снижает нагрузку на процессор.
3. **Перевод (Translate)**: Галочки языков, на которые нужно переводить речь.
4. **Сеть (Network)**:
   * `Одиночный` - Локальный режим без сети.
   * `Создать комнату` - Вы становитесь хостом. Нажмите `Старт` и передайте ваш IP другу.
   * `Подключиться` - Введите IP друга и нажмите `Старт`.
5. **Язык (UI Lang)**: Переключение языка интерфейса. Некоторые языки переводятся на лету встроенной нейросетью.
6. **Ползунки**: Настройка прозрачности фона, размера окна и размера шрифта.
7. **Поиск**: Введите слово (например, никнейм или "помощь"), и оно подсветится желтым маркером во всей истории чата.
8. **Окно чата**: Отображает распознанную речь и переводы.

### Как подключиться к другу (Сеть)
Прямое подключение через интернет часто блокируется провайдерами (NAT). Самый надежный способ — использовать виртуальную локальную сеть.
1. Оба пользователя устанавливают бесплатный VPN (например, **Radmin VPN** или **ZeroTier**).
2. Один создает сеть, второй подключается к ней.
3. Хост в программе выбирает `Создать комнату` и нажимает `Старт`. (IP-адрес, который покажет программа, можно игнорировать).
4. Хост смотрит свой виртуальный IP-адрес в окне Radmin VPN (обычно начинается на `26.x.x.x` или `10.x.x.x`).
5. Второй игрок выбирает `Подключиться`, вводит этот виртуальный IP и нажимает `Старт`.

### Решение проблем
* **Процесс висит в диспетчере задач после закрытия:** Подождите пару секунд. Если не исчезает — завершите процесс `Subler_beta` вручную.
* **Высокое потребление ОЗУ (около 1.2 ГБ):** Это нормально для локальных нейросетей.
* **Ошибка прав доступа (PermissionError) при первом запуске:** Убедитесь, что антивирус не блокирует запись в папку `AppData`.
