# 🎮 Game Master Toolbox
> **VLC-Style Slideshow Hub & Safe Ren'Py Variables Editor**

A premium, all-in-one desktop utility designed for gamers and developers. This application provides two powerful tabs: a high-performance **VLC-style virtual slideshow & streaming player** (with zero disk space overhead for archived games) and a **secure variables/statistics modifier** to edit status, dialogue flags, or scores safely.

---

## 📸 Interface Preview

| 🖥️ Desktop Application (Tkinter GUI) | 🌐 Web Multimedia Hub (VLC Slideshow Player) |
| --- | --- |
| ![Desktop UI](desktop_app_showcase.png) | ![Web Hub UI](web_player_showcase.png) |

---

## ✨ Features

### 🎥 1. Diaporama VLC & Streaming Archives (Virtual Media Hub)
* **Real-time Engine Scan**: Instantly parses game directories for all major video (`.mp4`, `.webm`, `.mkv`, etc.) and image (`.png`, `.jpg`, `.webp`, `.gif`, etc.) formats.
* **Zero-Disk Decryption & Streaming**: Indexes and stream media files directly from compressed Ren'Py Archive (`.rpa` v2.0/v3.0) packages **in memory** using XOR security key decryption. No extraction or extra disk space required!
* **Range Requests (HTTP 206)**: Embedded multi-threaded HTTP server supports seekable streaming for high-definition videos.
* **Modern VLC-Style Web Player**: 
  * Responsive dark-themed GUI designed with Outfit/Jakarta Sans styling.
  * Interactive autoplay slideshow with custom delay intervals (3s, 5s, 10s, 15s).
  * Smart filter-based search system.
  * **Keyboard Shortcuts**: `Space` (Play/Pause), `ArrowRight` (Seek +5s / Next), `ArrowLeft` (Seek -5s / Previous).
* **Detailed Text Reports**: Auto-generates a clean catalog in `liste_scenes_trouvees.txt` sorted by subdirectory/archive.

### 🔧 2. Safe Variables & Stats Editor
* **Dialogue Script Parsing**: Automatically scans `.rpy` files to detect default user-modifiable variables.
* **Safe Stat Modding**: Modify numbers, strings, and boolean values in a simplified visual editor.
* **Fail-Safe Automatic Backup**: Creates a `.original_backup` of any script before the very first modification to ensure your game remains 100% stable.
* **Cache Management**: Auto-purges compiled `.rpyc` cache files on save so your changes take effect immediately inside the game.

---

## 🚀 Quick Start & Installation

### Prerequisites
* **Python 3.10+**
* No external dependencies are required! Uses only the Python Standard Library and `tkinter` (which comes pre-installed with standard Python distributions).

### Installation
Clone this repository to your local machine:
```bash
git clone https://github.com/your-username/game-master-toolbox.git
cd game-master-toolbox
```

### Running the App
Execute the main script using python:
```bash
python scan_game_media.py
```

---

## 📖 How to Use

1. **Scan Media**:
   - In the first tab, browse and select the root directory of your game.
   - Select your target filters (Videos, Images, or RPA virtual content).
   - Click `⚡ Trouver les Médias` (Find Media).
   - Once completed, click the large indigo button `▶️ OUVRIR LE DIAPORAMA AUTOMATIQUE VLC` to open the local web player in your browser, or double-click any row in the list to open it directly.

2. **Modify Variables**:
   - Navigate to the `🔧 MODIFICATEUR DE VARIABLES` tab.
   - Click `🔍 Détecter les Variables Modifiables`.
   - Select any variable from the list, type its new value in the text entry, and click `💾 Enregistrer la Modification`.
   - If you ever want to revert, select the variable and click `↩️ Restaurer la Sauvegarde d'Origine`.

---

## 🛠️ Tech Stack & Architecture

- **GUI**: Python `tkinter` & `ttk` with a custom slate-dark premium style layout.
- **Backend Server**: Multi-threaded `http.server.SimpleHTTPRequestHandler` combined with custom range headers handling.
- **RPA Parser**: Custom raw file byte reader utilizing `zlib` and `pickle` to decrypt game indexes without extracting archives.
- **Web Frontend**: HTML5 / CSS3 (harmonies, glassmorphism, responsive grid) / Vanilla ES6 Javascript.

---

## ⚖️ License
This project is open-source and available under the **MIT License**. Feel free to fork, customize, and share!
