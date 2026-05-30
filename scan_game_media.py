import os
import sys
import re
import json
import zlib
import pickle
import shutil
import socket
import threading
import urllib.parse
import http.server
import socketserver
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# ==============================================================================
# CONFIGURATION ET THÈME DE L'INTERFACE GRAPHIQUE (DESIGN SOMBRE PREMIUM)
# ==============================================================================
BG_MAIN = "#0F172A"       # Arrière-plan principal (Bleu ardoise très sombre)
BG_CARD = "#1E293B"       # Arrière-plan des conteneurs/cartes
BG_ENTRY = "#334155"      # Arrière-plan des champs de saisie
FG_TEXT = "#F8FAFC"       # Texte principal (Blanc brillant)
FG_MUTED = "#94A3B8"      # Texte secondaire (Gris bleuté)
ACCENT_COLOR = "#6366F1"  # Couleur d'accentuation (Indigo vibrant)
ACCENT_HOVER = "#4F46E5"  # Couleur d'accentuation au survol
SUCCESS_COLOR = "#10B981" # Vert pour les succès
ERROR_COLOR = "#EF4444"   # Rouge pour les erreurs
WARNING_COLOR = "#F59E0B" # Orange/Ambre pour les avertissements et boutons de sauvegarde

FONT_TITLE = ("Segoe UI", 16, "bold")
FONT_SUBTITLE = ("Segoe UI", 9, "normal")
FONT_NORMAL = ("Segoe UI", 10, "normal")
FONT_BOLD = ("Segoe UI", 10, "bold")

# ==============================================================================
# MODÈLE DE L'APPLICATION WEB DU LECTEUR (HUB MULTIMÉDIA DIAPORAMA STYLE VLC)
# Servi à la racine du serveur local. Supporte la lecture directe en streaming RPA.
# ==============================================================================
HTML_PLAYER_TEMPLATE = """<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Game Master VLC-Style Media Hub</title>
    <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --bg-base: #090d16;
            --bg-surface: #111827;
            --bg-element: #1f2937;
            --bg-active: #374151;
            --text-main: #f9fafb;
            --text-muted: #9ca3af;
            --accent: #6366f1;
            --accent-hover: #4f46e5;
            --success: #10b981;
            --warning: #f59e0b;
            --border: #1f2937;
        }

        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
            font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
        }

        body {
            background-color: var(--bg-base);
            color: var(--text-main);
            height: 100vh;
            overflow: hidden;
            display: flex;
            flex-direction: column;
        }

        header {
            background-color: var(--bg-surface);
            padding: 15px 25px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-bottom: 1px solid var(--border);
            height: 70px;
        }

        .header-title {
            display: flex;
            align-items: center;
            gap: 10px;
        }

        .header-title h1 {
            font-size: 1.25rem;
            font-weight: 700;
            background: linear-gradient(135deg, #818cf8 0%, #c084fc 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .header-badge {
            background-color: rgba(99, 102, 241, 0.15);
            color: #818cf8;
            padding: 2px 8px;
            border-radius: 99px;
            font-size: 0.75rem;
            font-weight: 600;
        }

        .diaporama-banner {
            display: flex;
            align-items: center;
            gap: 15px;
            background-color: rgba(245, 158, 11, 0.1);
            border: 1px solid rgba(245, 158, 11, 0.2);
            padding: 8px 15px;
            border-radius: 8px;
            font-size: 0.85rem;
        }

        .diaporama-status {
            color: var(--warning);
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 6px;
        }

        .app-container {
            display: flex;
            flex: 1;
            height: calc(100vh - 70px);
            overflow: hidden;
        }

        .sidebar {
            width: 340px;
            background-color: var(--bg-surface);
            border-right: 1px solid var(--border);
            display: flex;
            flex-direction: column;
            height: 100%;
        }

        .search-container {
            padding: 15px;
            border-bottom: 1px solid var(--border);
            display: flex;
            flex-direction: column;
            gap: 10px;
        }

        .search-box {
            width: 100%;
            padding: 10px 15px;
            background-color: var(--bg-element);
            border: 1px solid var(--border);
            border-radius: 8px;
            color: var(--text-main);
            outline: none;
            transition: all 0.2s;
            font-size: 0.9rem;
        }

        .search-box:focus {
            border-color: var(--accent);
        }

        .btn-play-all {
            width: 100%;
            background-color: var(--success);
            color: white;
            border: none;
            padding: 10px;
            border-radius: 8px;
            font-weight: 700;
            cursor: pointer;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
            font-size: 0.9rem;
            transition: opacity 0.2s;
        }

        .btn-play-all:hover {
            opacity: 0.9;
        }

        .file-list {
            flex: 1;
            overflow-y: auto;
            padding: 10px 0;
        }

        .folder-group {
            margin-bottom: 5px;
        }

        .folder-header {
            display: flex;
            align-items: center;
            padding: 8px 15px;
            cursor: pointer;
            font-weight: 600;
            font-size: 0.8rem;
            color: var(--text-muted);
            background-color: rgba(255, 255, 255, 0.01);
            user-select: none;
            border-bottom: 1px solid rgba(255, 255, 255, 0.02);
        }

        .folder-icon {
            margin-right: 8px;
            font-size: 0.7rem;
        }

        .folder-content {
            display: block;
        }

        .folder-group.collapsed .folder-content {
            display: none;
        }

        .file-item {
            display: flex;
            align-items: center;
            padding: 10px 20px;
            cursor: pointer;
            transition: all 0.2s;
            font-size: 0.85rem;
            border-left: 3px solid transparent;
            gap: 12px;
        }

        .file-item:hover {
            background-color: var(--bg-element);
        }

        .file-item.active {
            background-color: rgba(99, 102, 241, 0.08);
            border-left-color: var(--accent);
            color: #818cf8;
            font-weight: 500;
        }

        .file-icon {
            font-size: 1.1rem;
            flex-shrink: 0;
        }

        .file-info {
            display: flex;
            flex-direction: column;
            width: calc(100% - 30px);
            overflow: hidden;
        }

        .file-name {
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .file-size {
            font-size: 0.7rem;
            color: var(--text-muted);
            margin-top: 2px;
        }

        .viewer-container {
            flex: 1;
            display: flex;
            flex-direction: column;
            height: 100%;
            background-color: var(--bg-base);
            position: relative;
        }

        .viewer-viewport {
            flex: 1;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
            overflow: hidden;
            position: relative;
        }

        video {
            max-width: 100%;
            max-height: 100%;
            border-radius: 8px;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.7);
            background-color: #000;
            outline: none;
        }

        .image-viewer {
            max-width: 100%;
            max-height: 100%;
            border-radius: 8px;
            box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.7);
            object-fit: contain;
            background-color: rgba(255,255,255,0.01);
            padding: 5px;
        }

        .welcome-screen {
            text-align: center;
            max-width: 500px;
            padding: 40px;
        }

        .welcome-icon {
            font-size: 4.5rem;
            margin-bottom: 20px;
        }

        .welcome-screen h3 {
            font-size: 1.5rem;
            font-weight: 700;
            margin-bottom: 10px;
        }

        .welcome-screen p {
            color: var(--text-muted);
            font-size: 0.9rem;
            line-height: 1.6;
            margin-bottom: 25px;
        }

        .details-panel {
            background-color: var(--bg-surface);
            padding: 15px 25px;
            border-top: 1px solid var(--border);
            display: flex;
            align-items: center;
            justify-content: flex-start;
            min-height: 85px;
            gap: 20px;
        }

        .player-nav-controls {
            display: flex;
            gap: 8px;
            flex-shrink: 0;
        }

        .details-info {
            flex: 1;
            overflow: hidden;
        }

        .details-info h4 {
            font-size: 0.95rem;
            font-weight: 600;
            margin-bottom: 4px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .details-info p {
            font-size: 0.8rem;
            color: var(--text-muted);
            font-family: monospace;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .slideshow-settings {
            display: flex;
            align-items: center;
            gap: 15px;
            background-color: var(--bg-element);
            padding: 8px 15px;
            border-radius: 8px;
            border: 1px solid var(--border);
            font-size: 0.85rem;
        }

        .slideshow-settings label {
            font-weight: 600;
            color: var(--text-muted);
        }

        .slideshow-settings select {
            background: var(--bg-surface);
            color: var(--text-main);
            border: 1px solid var(--border);
            padding: 3px 8px;
            border-radius: 4px;
            outline: none;
            cursor: pointer;
        }

        .btn {
            background-color: var(--bg-element);
            color: var(--text-main);
            border: 1px solid var(--border);
            padding: 8px 16px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 0.85rem;
            font-weight: 600;
            transition: all 0.2s;
            display: inline-flex;
            align-items: center;
            gap: 8px;
        }

        .btn:hover {
            background-color: var(--bg-active);
        }

        .btn-active {
            background-color: var(--warning);
            color: #000;
            border-color: var(--warning);
        }
        .btn-active:hover {
            background-color: #fbbf24;
        }

        .unsupported-format {
            text-align: center;
            padding: 40px;
            background-color: var(--bg-surface);
            border-radius: 12px;
            border: 1px dashed var(--border);
            max-width: 500px;
        }
        .unsupported-format h3 {
            margin-bottom: 10px;
            color: var(--warning);
        }
        .unsupported-format p {
            font-size: 0.9rem;
            color: var(--text-muted);
            margin-bottom: 20px;
            line-height: 1.5;
        }
        .unsupported-format .btn {
            background-color: var(--accent);
            border-color: var(--accent);
            color: white;
        }
        .unsupported-format .btn:hover {
            background-color: var(--accent-hover);
        }
    </style>
</head>
<body>
    <header>
        <div class="header-title">
            <span>🎬</span>
            <h1>LECTEUR DIAPORAMA VLC</h1>
            <span class="header-badge" id="total-count">0 Média(s)</span>
        </div>
        
        <div class="diaporama-banner" id="diaporama-banner" style="display: none;">
            <div class="diaporama-status">
                <span style="font-size: 1rem; animation: pulse 1s infinite;">●</span>
                MODE DIAPORAMA ACTIF
            </div>
            <div id="diaporama-countdown">Suivant dans 5s...</div>
        </div>
    </header>

    <div class="app-container">
        <aside class="sidebar">
            <div class="search-container">
                <button class="btn-play-all" id="btn-play-all">▶️ Lancer le Diaporama Automatique</button>
                <input type="text" id="search-input" class="search-box" placeholder="Rechercher une animation...">
            </div>
            <div class="file-list" id="file-list-container">
                <div style="padding: 20px; text-align: center; color: var(--text-muted); font-size: 0.9rem;">
                    Chargement de la playlist...
                </div>
            </div>
        </aside>

        <main class="viewer-container">
            <div class="viewer-viewport" id="viewer-viewport">
                <div class="welcome-screen">
                    <div class="welcome-icon">📺</div>
                    <h3>Votre Playlist d'Animations & Vidéos</h3>
                    <p>Ce hub affiche uniquement vos fichiers vidéos et images de jeu. Les fichiers de code complexes ont été nettoyés ! Sélectionnez une ligne ou cliquez sur le bouton vert ci-dessus pour lancer le diaporama.</p>
                    <button class="btn" id="btn-welcome-start" style="background-color: var(--accent); border: none;">▶️ Commencer la lecture</button>
                </div>
            </div>

            <div class="details-panel" id="details-panel" style="display: none;">
                <div class="player-nav-controls">
                    <button class="btn" id="btn-prev" title="Média Précédent">⏮️ Précédent</button>
                    <button class="btn" id="btn-play-pause" title="Play / Pause">⏸️ Pause</button>
                    <button class="btn" id="btn-toggle-loop" title="Boucler la vidéo en continu">🔁 Boucler</button>
                    <button class="btn" id="btn-next" title="Média Suivant">Suivant ⏭️</button>
                </div>
                
                <div class="details-info">
                    <h4 id="active-file-name">Nom_du_fichier.mp4</h4>
                    <p id="active-file-path">Dossier / Chemin...</p>
                </div>

                <div class="slideshow-settings">
                    <label for="slide-duration">Durée image :</label>
                    <select id="slide-duration">
                        <option value="3000">3 secondes</option>
                        <option value="5000" selected>5 secondes</option>
                        <option value="10000">10 secondes</option>
                        <option value="15000">15 secondes</option>
                    </select>
                    
                    <button class="btn" id="btn-toggle-diaporama">🔁 Diaporama Automatique</button>
                </div>
            </div>
        </main>
    </div>

    <script>
        let allFiles = [];
        let currentFileIndex = -1;
        
        let isDiaporamaActive = false;
        let diaporamaTimer = null;
        let countdownTimer = null;
        let imageDuration = 5000;
        let secondsLeft = 5;
        let isLoopActive = false;

        const videoExtensions = ['.mp4', '.webm', '.mkv', '.avi', '.ogv', '.wmv', '.flv'];
        const imageExtensions = ['.png', '.jpg', '.jpeg', '.gif', '.webp', '.bmp', '.tga', '.dds'];

        window.addEventListener('DOMContentLoaded', () => {
            fetch('/files.json')
                .then(res => res.json())
                .then(data => {
                    allFiles = data;
                    document.getElementById('total-count').textContent = `${allFiles.length} Fichier(s)`;
                    renderFileList(allFiles);
                    
                    const urlParams = new URLSearchParams(window.location.search);
                    const fileParam = urlParams.get('file');
                    if (fileParam) {
                        const index = allFiles.findIndex(f => f.rel_path === fileParam);
                        if (index !== -1) {
                            selectFile(index);
                        }
                    }
                })
                .catch(err => {
                    document.getElementById('file-list-container').innerHTML = 
                        `<div style="padding: 20px; text-align: center; color: #ef4444; font-size: 0.9rem;">
                            Erreur de chargement : ${err.message}
                         </div>`;
                });

            document.getElementById('search-input').addEventListener('input', (e) => {
                const query = e.target.value.toLowerCase().trim();
                const filtered = allFiles.filter(f => 
                    f.name.toLowerCase().includes(query) || 
                    f.rel_path.toLowerCase().includes(query)
                );
                renderFileList(filtered);
            });

            document.getElementById('btn-prev').addEventListener('click', () => { resetDiaporamaTimer(); playPrev(); });
            document.getElementById('btn-next').addEventListener('click', () => { resetDiaporamaTimer(); playNext(); });
            document.getElementById('btn-play-pause').addEventListener('click', togglePlayPause);
            
            document.getElementById('btn-play-all').addEventListener('click', startFullDiaporama);
            document.getElementById('btn-welcome-start').addEventListener('click', () => selectFile(0));
            document.getElementById('btn-toggle-diaporama').addEventListener('click', toggleDiaporamaMode);
            document.getElementById('btn-toggle-loop').addEventListener('click', toggleVideoLoop);
            
            document.getElementById('slide-duration').addEventListener('change', (e) => {
                imageDuration = parseInt(e.target.value);
                if (isDiaporamaActive && currentFileIndex !== -1 && !isVideoFile(allFiles[currentFileIndex].ext)) {
                    resetDiaporamaTimer();
                    startDiaporamaCountdown(imageDuration);
                }
            });
        });

        function isVideoFile(ext) {
            return videoExtensions.includes(ext.toLowerCase());
        }

        function renderFileList(files) {
            const container = document.getElementById('file-list-container');
            container.innerHTML = '';

            if (files.length === 0) {
                container.innerHTML = 
                    `<div style="padding: 20px; text-align: center; color: var(--text-muted); font-size: 0.9rem;">
                        Aucun média trouvé.
                     </div>`;
                return;
            }

            const groups = {};
            files.forEach(file => {
                const parts = file.rel_path.split('/');
                parts.pop();
                const dir = parts.join('/') || 'Dossier racine du jeu';
                if (!groups[dir]) groups[dir] = [];
                groups[dir].push(file);
            });

            for (const dir in groups) {
                const folderDiv = document.createElement('div');
                folderDiv.className = 'folder-group';
                
                const header = document.createElement('div');
                header.className = 'folder-header';
                header.innerHTML = `<span class="folder-icon">▼</span>📁 ${dir}`;
                
                const content = document.createElement('div');
                content.className = 'folder-content';

                groups[dir].forEach(file => {
                    const globalIndex = allFiles.findIndex(f => f.rel_path === file.rel_path);
                    const item = document.createElement('div');
                    item.className = `file-item ${globalIndex === currentFileIndex ? 'active' : ''}`;
                    item.id = `item-${globalIndex}`;
                    
                    const isVid = isVideoFile(file.ext);
                    const icon = isVid ? '🎥' : '🖼️';
                    
                    item.innerHTML = `
                        <span class="file-icon">${icon}</span>
                        <div class="file-info">
                            <span class="file-name" title="${file.name}">${file.name}</span>
                            <span class="file-size">${file.size}</span>
                        </div>
                    `;
                    
                    item.addEventListener('click', () => {
                        resetDiaporamaTimer();
                        selectFile(globalIndex);
                    });
                    content.appendChild(item);
                });

                header.addEventListener('click', () => {
                    folderDiv.classList.toggle('collapsed');
                    header.querySelector('.folder-icon').textContent = folderDiv.classList.contains('collapsed') ? '▶' : '▼';
                });

                folderDiv.appendChild(header);
                folderDiv.appendChild(content);
                container.appendChild(folderDiv);
            }
        }

        function selectFile(index) {
            if (index < 0 || index >= allFiles.length) return;
            
            const activeItem = document.querySelector('.file-item.active');
            if (activeItem) activeItem.classList.remove('active');

            currentFileIndex = index;
            const file = allFiles[index];

            const newItem = document.getElementById(`item-${index}`);
            if (newItem) {
                newItem.classList.add('active');
                newItem.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
            }

            document.getElementById('details-panel').style.display = 'flex';
            document.getElementById('active-file-name').textContent = file.name;
            document.getElementById('active-file-path').textContent = file.rel_path;

            const viewport = document.getElementById('viewer-viewport');
            viewport.innerHTML = '';

            const ext = file.ext.toLowerCase();
            const sourceUrl = `/media/${encodeURIComponent(file.rel_path)}`;

            if (videoExtensions.includes(ext)) {
                const video = document.createElement('video');
                video.src = sourceUrl;
                video.controls = true;
                video.autoplay = true;
                video.loop = isLoopActive;
                
                video.addEventListener('ended', () => {
                    if (isDiaporamaActive) {
                        playNext();
                    }
                });

                video.addEventListener('play', () => {
                    document.getElementById('btn-play-pause').textContent = "⏸️ Pause";
                    stopCountdown();
                });

                video.addEventListener('pause', () => {
                    document.getElementById('btn-play-pause').textContent = "▶️ Lecture";
                });

                viewport.appendChild(video);
            } 
            else if (imageExtensions.includes(ext)) {
                const img = document.createElement('img');
                img.className = 'image-viewer';
                img.src = sourceUrl;
                viewport.appendChild(img);

                if (isDiaporamaActive) {
                    startDiaporamaCountdown(imageDuration);
                }
            } 
            else {
                viewport.innerHTML = `
                    <div class="unsupported-format">
                        <h3>🎬 Animation Spéciale (${ext.toUpperCase()})</h3>
                        <p>Le fichier <strong>${file.name}</strong> nécessite un logiciel externe ou le moteur de jeu pour être joué en plein écran.</p>
                    </div>
                `;

                if (isDiaporamaActive) {
                    startDiaporamaCountdown(5000);
                }
            }
        }

        function playNext() {
            if (allFiles.length === 0) return;
            let nextIndex = currentFileIndex + 1;
            if (nextIndex >= allFiles.length) nextIndex = 0;
            selectFile(nextIndex);
        }

        function playPrev() {
            if (allFiles.length === 0) return;
            let prevIndex = currentFileIndex - 1;
            if (prevIndex < 0) prevIndex = allFiles.length - 1;
            selectFile(prevIndex);
        }

        function togglePlayPause() {
            const video = document.querySelector('video');
            if (video) {
                if (video.paused) video.play();
                else video.pause();
            } else {
                toggleDiaporamaMode();
            }
        }

        function startFullDiaporama() {
            isDiaporamaActive = true;
            updateDiaporamaUI();
            selectFile(0);
        }

        function toggleDiaporamaMode() {
            isDiaporamaActive = !isDiaporamaActive;
            updateDiaporamaUI();
            
            if (isDiaporamaActive) {
                if (currentFileIndex === -1) {
                    selectFile(0);
                } else {
                    const file = allFiles[currentFileIndex];
                    if (!isVideoFile(file.ext)) {
                        startDiaporamaCountdown(imageDuration);
                    }
                }
            } else {
                resetDiaporamaTimer();
            }
        }

        function updateDiaporamaUI() {
            const btn = document.getElementById('btn-toggle-diaporama');
            const banner = document.getElementById('diaporama-banner');
            
            if (isDiaporamaActive) {
                btn.classList.add('btn-active');
                banner.style.display = 'flex';
            } else {
                btn.classList.remove('btn-active');
                banner.style.display = 'none';
            }
        }

        function toggleVideoLoop() {
            isLoopActive = !isLoopActive;
            const btn = document.getElementById('btn-toggle-loop');
            const video = document.querySelector('video');
            
            if (isLoopActive) {
                btn.classList.add('btn-active');
                btn.textContent = "🔁 Boucle : On";
                if (video) video.loop = true;
            } else {
                btn.classList.remove('btn-active');
                btn.textContent = "🔁 Boucler";
                if (video) video.loop = false;
            }
        }

        function startDiaporamaCountdown(duration) {
            resetDiaporamaTimer();
            
            secondsLeft = Math.ceil(duration / 1000);
            document.getElementById('diaporama-countdown').textContent = `Suivant dans ${secondsLeft}s...`;
            
            countdownTimer = setInterval(() => {
                secondsLeft--;
                if (secondsLeft <= 0) {
                    clearInterval(countdownTimer);
                } else {
                    document.getElementById('diaporama-countdown').textContent = `Suivant dans ${secondsLeft}s...`;
                }
            }, 1000);

            diaporamaTimer = setTimeout(() => {
                playNext();
            }, duration);
        }

        function stopCountdown() {
            if (countdownTimer) clearInterval(countdownTimer);
            document.getElementById('diaporama-countdown').textContent = `Vidéo en cours...`;
        }

        function resetDiaporamaTimer() {
            if (diaporamaTimer) clearTimeout(diaporamaTimer);
            if (countdownTimer) clearInterval(countdownTimer);
        }

        window.addEventListener('keydown', (e) => {
            if (e.code === 'Space') {
                e.preventDefault();
                togglePlayPause();
            } else if (e.code === 'ArrowRight') {
                const video = document.querySelector('video');
                if (video) video.currentTime += 5;
                else { resetDiaporamaTimer(); playNext(); }
            } else if (e.code === 'ArrowLeft') {
                const video = document.querySelector('video');
                if (video) video.currentTime -= 5;
                else { resetDiaporamaTimer(); playPrev(); }
            }
        });
    </script>
</body>
</html>
"""

# ==============================================================================
# SERVEUR HTTP LOCAL MULTI-THREADÉ (AVEC RANGE REQUESTS POUR FLUIDITÉ)
# ==============================================================================
class ThreadingHTTPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    
    def __init__(self, server_address, RequestHandlerClass, app_instance):
        self.app_instance = app_instance
        super().__init__(server_address, RequestHandlerClass)

class LocalMediaRequestHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def do_GET(self):
        # Décoder entièrement l'URL pour gérer proprement les paramètres encodés dans les flux virtuels RPA
        full_url = urllib.parse.unquote(self.path)
        
        if "?" in full_url:
            path, query_str = full_url.split("?", 1)
            query = urllib.parse.parse_qs(query_str)
        else:
            path = full_url
            query = {}
            
        parsed_url = urllib.parse.urlparse(self.path)
        
        # Racine : Renvoie le hub de diaporama Web VLC
        if path == "/" or path == "/index.html" or parsed_url.path == "/" or parsed_url.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_PLAYER_TEMPLATE.encode('utf-8'))
            return
            
        # Exposer la liste des fichiers
        elif path == "/files.json" or parsed_url.path == "/files.json":
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            
            root_path = Path(self.server.app_instance.game_path_var.get()).resolve()
            files_list = []
            
            for f in self.server.app_instance.found_files:
                if f["path"].startswith("rpa_stream"):
                    # Si c'est un flux virtuel, son relative_path est déjà le chemin virtuel
                    rel_p = f["path"]
                else:
                    abs_p = Path(f["path"])
                    try:
                        rel_p = str(abs_p.relative_to(root_path)).replace("\\", "/")
                    except ValueError:
                        rel_p = str(abs_p)
                    
                files_list.append({
                    "name": f["name"],
                    "rel_path": rel_p,
                    "size": f["size"],
                    "ext": f["ext"]
                })
                
            self.wfile.write(json.dumps(files_list).encode('utf-8'))
            return
            
        # Lancement système externe (désactivé pour les flux RPA)
        elif path == "/launch" or parsed_url.path == "/launch":
            query = urllib.parse.parse_qs(parsed_url.query)
            file_param = query.get("file", [None])[0]
            
            if file_param:
                if file_param.startswith("rpa_stream"):
                    self.send_error(400, "Lancement externe impossible pour les flux virtuels RPA")
                    return
                    
                root_dir = Path(self.server.app_instance.game_path_var.get()).resolve()
                abs_path = (root_dir / file_param).resolve()
                
                try:
                    if root_dir in abs_path.parents or abs_path == root_dir:
                        if abs_path.exists():
                            os.startfile(str(abs_path))
                            self.send_response(200)
                            self.send_header("Content-Type", "application/json")
                            self.end_headers()
                            self.wfile.write(b'{"status": "launched"}')
                            return
                except Exception as e:
                    self.send_error(500, f"Erreur : {str(e)}")
                    return
            self.send_error(400, "Chemin invalide")
            return
            
        # Point d'accès de lecture de médias (Physique ou Virtuel RPA)
        elif path.startswith("/media/rpa_stream") or parsed_url.path.startswith("/media/rpa_stream") or "rpa_path" in query:
            rpa_path = query.get("rpa_path", [None])[0]
            offset = int(query.get("offset", ["0"])[0])
            length = int(query.get("length", ["0"])[0])
            ext = query.get("ext", [""])[0]
            
            if rpa_path and length > 0:
                self.serve_rpa_file_with_ranges(rpa_path, offset, length, ext)
            else:
                self.send_error(400, "Paramètres de flux RPA invalides")
            return
            
        elif path.startswith("/media/"):
            relative_media_path = path[7:]
            root_dir = Path(self.server.app_instance.game_path_var.get()).resolve()
            abs_path = (root_dir / relative_media_path).resolve()
            
            try:
                if root_dir in abs_path.parents or abs_path == root_dir:
                    if abs_path.is_file():
                        self.serve_file_with_ranges(abs_path)
                        return
            except Exception:
                pass
                
            self.send_error(404, "Média introuvable")
            return
            
        else:
            self.send_error(404, "Ressource introuvable")

    def serve_file_with_ranges(self, filepath):
        """Sert un fichier physique standard par blocs avec prise en charge HTTP 206 (Ranges)."""
        try:
            stat = filepath.stat()
            size = stat.st_size
            
            start = 0
            end = size - 1
            is_partial = False
            
            range_header = self.headers.get('Range')
            if range_header and range_header.startswith('bytes='):
                is_partial = True
                ranges = range_header[6:].split('-')
                if ranges[0]:
                    start = int(ranges[0])
                if len(ranges) > 1 and ranges[1]:
                    end = int(ranges[1])
                
                if start >= size:
                    self.send_error(416, "Range invalide")
                    return
                if end >= size:
                    end = size - 1
            
            content_length = end - start + 1
            
            suffix = filepath.suffix.lower()
            content_type = "application/octet-stream"
            if suffix == ".mp4":
                content_type = "video/mp4"
            elif suffix == ".webm":
                content_type = "video/webm"
            elif suffix == ".mkv":
                content_type = "video/x-matroska"
            elif suffix == ".avi":
                content_type = "video/x-msvideo"
            elif suffix == ".ogv":
                content_type = "video/ogg"
            elif suffix == ".wmv":
                content_type = "video/x-ms-wmv"
            elif suffix in (".png", ".apng"):
                content_type = "image/png"
            elif suffix in (".jpg", ".jpeg"):
                content_type = "image/jpeg"
            elif suffix == ".gif":
                content_type = "image/gif"
            elif suffix == ".webp":
                content_type = "image/webp"
            elif suffix == ".bmp":
                content_type = "image/bmp"
                
            if is_partial:
                self.send_response(206)
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            else:
                self.send_response(200)
                
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(content_length))
            self.send_header("Accept-Ranges", "bytes")
            self.end_headers()
            
            with open(filepath, 'rb') as f:
                f.seek(start)
                remaining = content_length
                while remaining > 0:
                    chunk_size = min(remaining, 64 * 1024)
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
        except ConnectionAbortedError:
            pass
        except Exception as e:
            try:
                self.send_error(500, f"Erreur : {str(e)}")
            except Exception:
                pass

    def serve_rpa_file_with_ranges(self, rpa_path, offset, file_len, ext):
        """
        Sert en streaming direct et à la volée une section d'une archive RPA (Ren'Py Archive),
        en prenant en charge HTTP 206 (Range Requests). Évite d'extraire le fichier sur le disque.
        """
        try:
            rpa_path = Path(rpa_path).resolve()
            if not rpa_path.is_file():
                self.send_error(404, "Archive RPA introuvable")
                return

            size = file_len
            start = 0
            end = size - 1
            is_partial = False
            
            range_header = self.headers.get('Range')
            if range_header and range_header.startswith('bytes='):
                is_partial = True
                ranges = range_header[6:].split('-')
                if ranges[0]:
                    start = int(ranges[0])
                if len(ranges) > 1 and ranges[1]:
                    end = int(ranges[1])
                
                if start >= size:
                    self.send_error(416, "Range RPA invalide")
                    return
                if end >= size:
                    end = size - 1
            
            content_length = end - start + 1
            
            # Types MIME
            content_type = "application/octet-stream"
            if ext == ".mp4":
                content_type = "video/mp4"
            elif ext == ".webm":
                content_type = "video/webm"
            elif ext == ".mkv":
                content_type = "video/x-matroska"
            elif ext == ".avi":
                content_type = "video/x-msvideo"
            elif ext == ".ogv":
                content_type = "video/ogg"
            elif ext == ".wmv":
                content_type = "video/x-ms-wmv"
            elif ext in (".png", ".apng"):
                content_type = "image/png"
            elif ext in (".jpg", ".jpeg"):
                content_type = "image/jpeg"
            elif ext == ".gif":
                content_type = "image/gif"
            elif ext == ".webp":
                content_type = "image/webp"
            elif ext == ".bmp":
                content_type = "image/bmp"

            if is_partial:
                self.send_response(206)
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            else:
                self.send_response(200)
                
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(content_length))
            self.send_header("Accept-Ranges", "bytes")
            self.end_headers()
            
            # Lecture partielle de l'archive RPA
            with open(rpa_path, 'rb') as f:
                # Seek à la position absolue dans l'archive RPA (offset du fichier + offset demandé par le navigateur)
                f.seek(offset + start)
                remaining = content_length
                while remaining > 0:
                    chunk_size = min(remaining, 64 * 1024)
                    chunk = f.read(chunk_size)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
        except ConnectionAbortedError:
            pass
        except Exception as e:
            try:
                self.send_error(500, f"Erreur : {str(e)}")
            except Exception:
                pass

# ==============================================================================
# APPLICATION DE BUREAU TKINTER
# ==============================================================================
class GameMediaScannerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        
        self.title("Game Master Tools - Diaporama VLC & Variables Editor")
        self.geometry("1150x700")
        self.configure(bg=BG_MAIN)
        self.minsize(950, 600)
        
        # Extensions multimédias cibles
        self.extensions_video = {".mp4", ".webm", ".mkv", ".avi", ".ogv", ".wmv", ".flv", ".bik", ".bk2"}
        self.extensions_image = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".bmp", ".tga", ".dds"}
        
        # Variables de contrôle
        self.game_path_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Sélectionnez le dossier de votre jeu pour démarrer.")
        self.progress_var = tk.DoubleVar(value=0.0)
        
        self.found_files = [] 
        self.found_variables = [] 
        self.is_scanning = False
        self.is_scanning_vars = False
        
        self.selected_var_index = -1
        
        # Démarrage du serveur Web local
        self.server_port = self.start_local_server()
        
        # Initialisation de l'interface
        self.setup_styles()
        self.create_interface()

    def format_size_bytes(self, size_bytes):
        """Formate le poids d'un fichier de manière lisible pour un humain."""
        if size_bytes < 1024:
            return f"{size_bytes} o"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} Ko"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} Mo"

    def start_local_server(self):
        port = 8080
        while port < 9000:
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.bind(('127.0.0.1', port))
                s.close()
                
                server = ThreadingHTTPServer(('127.0.0.1', port), LocalMediaRequestHandler, self)
                server_thread = threading.Thread(target=server.serve_forever)
                server_thread.daemon = True
                server_thread.start()
                return port
            except OSError:
                port += 1
        return 8080

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", background=BG_MAIN, foreground=FG_TEXT, font=FONT_NORMAL)
        
        style.configure("TNotebook", background=BG_MAIN, borderwidth=0)
        style.configure("TNotebook.Tab", background=BG_CARD, foreground=FG_MUTED, font=FONT_BOLD, padding=(20, 8), borderwidth=0)
        style.map("TNotebook.Tab", 
                  background=[("selected", ACCENT_COLOR), ("active", BG_ENTRY)],
                  foreground=[("selected", "#FFFFFF"), ("active", FG_TEXT)])
        
        style.configure("Treeview",
                        background=BG_CARD,
                        foreground=FG_TEXT,
                        rowheight=26,
                        fieldbackground=BG_CARD,
                        bordercolor=BG_CARD,
                        borderwidth=0)
        style.map("Treeview",
                  background=[("selected", ACCENT_COLOR)],
                  foreground=[("selected", "#FFFFFF")])
        
        style.configure("Treeview.Heading",
                        background=BG_ENTRY,
                        foreground=FG_TEXT,
                        font=FONT_BOLD,
                        borderwidth=0)
        style.map("Treeview.Heading",
                  background=[("active", ACCENT_COLOR)])

        style.configure("Custom.Horizontal.TProgressbar",
                        troughcolor=BG_CARD,
                        background=ACCENT_COLOR,
                        thickness=6)

    def create_interface(self):
        # ----------------------------------------------------------------------
        # EN-TÊTE
        # ----------------------------------------------------------------------
        header_frame = tk.Frame(self, bg=BG_MAIN, padx=20, pady=15)
        header_frame.pack(fill="x")
        
        title_label = tk.Label(header_frame, text="🎮 GAME MASTER TOOLBOX", font=FONT_TITLE, fg=FG_TEXT, bg=BG_MAIN)
        title_label.pack(anchor="w")
        
        subtitle_label = tk.Label(
            header_frame, 
            text="Lecteur de diaporamas VLC instantané sans copie disque ET Modificateur sécurisé de statistiques (HP, douleur, succès, etc.)",
            font=FONT_SUBTITLE, fg=FG_MUTED, bg=BG_MAIN
        )
        subtitle_label.pack(anchor="w", pady=(2, 0))

        # ----------------------------------------------------------------------
        # DOUBLE ONGLET
        # ----------------------------------------------------------------------
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=5)
        
        self.tab_media = tk.Frame(self.notebook, bg=BG_MAIN)
        self.tab_variables = tk.Frame(self.notebook, bg=BG_MAIN)
        
        self.notebook.add(self.tab_media, text="🎥 DIAPORAMA VLC & STREAMING ARCHIVES")
        self.notebook.add(self.tab_variables, text="🔧 MODIFICATEUR DE VARIABLES & STATS")

        self.setup_media_tab()
        self.setup_variables_tab()

        # ----------------------------------------------------------------------
        # BARRE DE STATUT (EN BAS)
        # ----------------------------------------------------------------------
        status_frame = tk.Frame(self, bg=BG_CARD, padx=20, pady=8)
        status_frame.pack(fill="x", side="bottom")
        
        self.status_label = tk.Label(
            status_frame, 
            textvariable=self.status_var, 
            font=FONT_SUBTITLE, 
            fg=FG_MUTED, 
            bg=BG_CARD
        )
        self.status_label.pack(side="left")
        
        self.progress_bar = ttk.Progressbar(
            status_frame, 
            variable=self.progress_var, 
            maximum=100, 
            style="Custom.Horizontal.TProgressbar",
            mode="indeterminate",
            length=150
        )

    def setup_media_tab(self):
        folder_frame = tk.Frame(self.tab_media, bg=BG_MAIN, pady=10)
        folder_frame.pack(fill="x", padx=10)
        
        path_label = tk.Label(folder_frame, text="Dossier racine du jeu vidéo :", font=FONT_BOLD, fg=FG_TEXT, bg=BG_MAIN)
        path_label.pack(anchor="w", pady=(0, 4))
        
        input_frame = tk.Frame(folder_frame, bg=BG_MAIN)
        input_frame.pack(fill="x")
        
        self.path_entry = tk.Entry(
            input_frame, 
            textvariable=self.game_path_var, 
            font=FONT_NORMAL, 
            bg=BG_ENTRY, 
            fg=FG_TEXT, 
            insertbackground=FG_TEXT,
            relief="flat", 
            bd=7
        )
        self.path_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        browse_btn = tk.Button(
            input_frame, 
            text="📁 Parcourir...", 
            font=FONT_BOLD, 
            bg=BG_CARD, 
            fg=FG_TEXT,
            activebackground=ACCENT_COLOR, 
            activeforeground="#FFFFFF",
            relief="flat", 
            padx=15, 
            pady=4,
            command=self.browse_folder
        )
        browse_btn.pack(side="right")
        browse_btn.bind("<Enter>", lambda e: browse_btn.configure(bg=BG_ENTRY))
        browse_btn.bind("<Leave>", lambda e: browse_btn.configure(bg=BG_CARD))

        options_frame = tk.Frame(self.tab_media, bg=BG_MAIN, pady=5)
        options_frame.pack(fill="x", padx=10)
        
        self.filter_video_var = tk.BooleanVar(value=True)
        self.filter_image_var = tk.BooleanVar(value=True)
        self.extract_rpa_var = tk.BooleanVar(value=True)
        
        filter_label = tk.Label(options_frame, text="Rechercher :", font=FONT_BOLD, fg=FG_TEXT, bg=BG_MAIN)
        filter_label.pack(side="left", padx=(0, 10))
        
        chk_video = tk.Checkbutton(
            options_frame, text="🎥 Vidéos (.mp4, .webm, .bik)", 
            variable=self.filter_video_var, font=FONT_NORMAL,
            bg=BG_MAIN, fg=FG_TEXT, selectcolor=BG_CARD, activebackground=BG_MAIN, activeforeground=FG_TEXT
        )
        chk_video.pack(side="left", padx=8)
        
        chk_image = tk.Checkbutton(
            options_frame, text="🖼️ Images & Sprites (.png, .jpg, .webp, .gif)", 
            variable=self.filter_image_var, font=FONT_NORMAL,
            bg=BG_MAIN, fg=FG_TEXT, selectcolor=BG_CARD, activebackground=BG_MAIN, activeforeground=FG_TEXT
        )
        chk_image.pack(side="left", padx=8)
        
        chk_rpa = tk.Checkbutton(
            options_frame, text="📦 Indexer à la volée le contenu caché des archives (.rpa)", 
            variable=self.extract_rpa_var, font=FONT_BOLD,
            bg=BG_MAIN, fg=SUCCESS_COLOR, selectcolor=BG_CARD, activebackground=BG_MAIN, activeforeground=SUCCESS_COLOR
        )
        chk_rpa.pack(side="left", padx=15)
        
        self.scan_btn = tk.Button(
            options_frame, 
            text="⚡ Trouver les Médias", 
            font=FONT_BOLD, 
            bg=SUCCESS_COLOR, 
            fg="#FFFFFF",
            activebackground="#059669", 
            activeforeground="#FFFFFF",
            relief="flat", 
            padx=25, 
            pady=5,
            command=self.start_scan_thread
        )
        self.scan_btn.pack(side="right")
        self.scan_btn.bind("<Enter>", lambda e: self.scan_btn.configure(bg="#059669"))
        self.scan_btn.bind("<Leave>", lambda e: self.scan_btn.configure(bg=SUCCESS_COLOR))

        grid_container = tk.Frame(self.tab_media, bg=BG_CARD, padx=1, pady=1)
        grid_container.pack(fill="both", expand=True, padx=10, pady=(5, 10))
        
        scrollbar_y = ttk.Scrollbar(grid_container, orient="vertical")
        scrollbar_y.pack(side="right", fill="y")
        
        scrollbar_x = ttk.Scrollbar(grid_container, orient="horizontal")
        scrollbar_x.pack(side="bottom", fill="x")
        
        columns = ("name", "ext", "size", "path")
        self.tree = ttk.Treeview(
            grid_container, 
            columns=columns, 
            show="headings", 
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )
        self.tree.pack(fill="both", expand=True)
        
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)
        
        self.tree.heading("name", text="Nom de l'Animation / Média")
        self.tree.heading("ext", text="Type")
        self.tree.heading("size", text="Poids")
        self.tree.heading("path", text="Emplacement (Physique ou Virtuel dans RPA)")
        
        self.tree.column("name", width=250, anchor="w")
        self.tree.column("ext", width=90, anchor="center")
        self.tree.column("size", width=90, anchor="e")
        self.tree.column("path", width=550, anchor="w")
        
        self.tree.bind("<Double-1>", lambda event: self.launch_selected_file())

        bottom_toolbar = tk.Frame(self.tab_media, bg=BG_MAIN, padx=10, pady=5)
        bottom_toolbar.pack(fill="x")
        
        self.web_hub_btn = tk.Button(
            bottom_toolbar, 
            text="▶️ OUVRIR LE DIAPORAMA AUTOMATIQUE VLC (LECTEUR EMBARQUÉ RAPIDE) ◀️", 
            font=FONT_BOLD, 
            bg=ACCENT_COLOR, 
            fg="#FFFFFF",
            activebackground=ACCENT_HOVER, 
            activeforeground="#FFFFFF",
            relief="flat", 
            padx=20, 
            pady=8,
            command=self.open_web_hub,
            state="disabled"
        )
        self.web_hub_btn.pack(side="left", padx=(0, 10))
        self.web_hub_btn.bind("<Enter>", lambda e: self.web_hub_btn.configure(bg=ACCENT_HOVER) if self.web_hub_btn["state"] != "disabled" else None)
        self.web_hub_btn.bind("<Leave>", lambda e: self.web_hub_btn.configure(bg=ACCENT_COLOR) if self.web_hub_btn["state"] != "disabled" else None)

        self.launch_btn = tk.Button(
            bottom_toolbar, 
            text="🎬 Jouer ce média", 
            font=FONT_BOLD, 
            bg=BG_CARD, 
            fg=FG_TEXT,
            relief="flat", 
            padx=15, 
            pady=8,
            command=self.launch_selected_file,
            state="disabled"
        )
        self.launch_btn.pack(side="left", padx=(0, 10))

        self.report_btn = tk.Button(
            bottom_toolbar, 
            text="📄 Ouvrir liste_scenes_trouvees.txt", 
            font=FONT_BOLD, 
            bg=BG_CARD, 
            fg=FG_TEXT,
            relief="flat", 
            padx=15, 
            pady=8,
            command=self.open_report_file,
            state="disabled"
        )
        self.report_btn.pack(side="left")

    def setup_variables_tab(self):
        info_frame = tk.Frame(self.tab_variables, bg=BG_CARD, padx=15, pady=10)
        info_frame.pack(fill="x", padx=10, pady=10)
        
        desc_title = tk.Label(info_frame, text="🔧 MODIFICATEUR DE VARIABLES & DE STATISTIQUES (SÉCURISÉ)", font=FONT_BOLD, fg=SUCCESS_COLOR, bg=BG_CARD)
        desc_title.pack(anchor="w")
        
        desc_text = tk.Label(
            info_frame, 
            text="Scanne les scripts de dialogues du jeu (.rpy) pour localiser les variables de configuration par défaut.\n"
                 "Vous pouvez modifier les HP, la douleur, l'or, les succès débloqués, etc. Une sauvegarde de secours unique (.original_backup)\n"
                 "est créée à la première modification pour garantir que vous ne détruirez jamais votre jeu !",
            font=FONT_SUBTITLE, fg=FG_TEXT, bg=BG_CARD, justify="left"
        )
        desc_text.pack(anchor="w", pady=(5, 0))

        action_vars_frame = tk.Frame(self.tab_variables, bg=BG_MAIN, pady=5)
        action_vars_frame.pack(fill="x", padx=10)
        
        self.scan_vars_btn = tk.Button(
            action_vars_frame, 
            text="🔍 Détecter les Variables Modifiables dans les Scripts", 
            font=FONT_BOLD, 
            bg=ACCENT_COLOR, 
            fg="#FFFFFF",
            activebackground=ACCENT_HOVER, 
            activeforeground="#FFFFFF",
            relief="flat", 
            padx=20, 
            pady=6,
            command=self.start_scan_variables_thread
        )
        self.scan_vars_btn.pack(side="left")
        self.scan_vars_btn.bind("<Enter>", lambda e: self.scan_vars_btn.configure(bg=ACCENT_HOVER))
        self.scan_vars_btn.bind("<Leave>", lambda e: self.scan_vars_btn.configure(bg=ACCENT_COLOR))

        grid_vars_container = tk.Frame(self.tab_variables, bg=BG_CARD, padx=1, pady=1)
        grid_vars_container.pack(fill="both", expand=True, padx=10, pady=(10, 10))
        
        scrollbar_y = ttk.Scrollbar(grid_vars_container, orient="vertical")
        scrollbar_y.pack(side="right", fill="y")
        
        columns = ("var_name", "var_value", "var_type", "var_file", "var_line")
        self.tree_vars = ttk.Treeview(
            grid_vars_container, 
            columns=columns, 
            show="headings", 
            yscrollcommand=scrollbar_y.set
        )
        self.tree_vars.pack(fill="both", expand=True)
        scrollbar_y.config(command=self.tree_vars.yview)
        
        self.tree_vars.heading("var_name", text="Nom de la Variable")
        self.tree_vars.heading("var_value", text="Valeur Actuelle")
        self.tree_vars.heading("var_type", text="Format détecté")
        self.tree_vars.heading("var_file", text="Fichier de script")
        self.tree_vars.heading("var_line", text="Ligne")
        
        self.tree_vars.column("var_name", width=220, anchor="w")
        self.tree_vars.column("var_value", width=180, anchor="center")
        self.tree_vars.column("var_type", width=120, anchor="center")
        self.tree_vars.column("var_file", width=400, anchor="w")
        self.tree_vars.column("var_line", width=80, anchor="center")
        
        self.tree_vars.bind("<<TreeviewSelect>>", self.on_variable_selected)

        self.edit_frame = tk.Frame(self.tab_variables, bg=BG_CARD, padx=15, pady=15)
        self.edit_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        self.active_var_label = tk.Label(self.edit_frame, text="Aucune variable sélectionnée. Sélectionnez-en une ci-dessus.", font=FONT_BOLD, fg=FG_MUTED, bg=BG_CARD)
        self.active_var_label.pack(side="left", padx=(0, 15))
        
        self.var_entry_val = tk.StringVar()
        self.var_entry = tk.Entry(self.edit_frame, textvariable=self.var_entry_val, font=FONT_NORMAL, bg=BG_ENTRY, fg=FG_TEXT, insertbackground=FG_TEXT, relief="flat", bd=5, width=20, state="disabled")
        self.var_entry.pack(side="left", padx=(0, 15))
        
        self.save_var_btn = tk.Button(
            self.edit_frame, 
            text="💾 Enregistrer la Modification", 
            font=FONT_BOLD, 
            bg=WARNING_COLOR, 
            fg="#000000",
            activebackground="#E5A93C", 
            activeforeground="#000000",
            relief="flat", 
            padx=15, 
            pady=5,
            command=self.save_variable_modification,
            state="disabled"
        )
        self.save_var_btn.pack(side="left", padx=(0, 10))
        
        self.restore_var_btn = tk.Button(
            self.edit_frame, 
            text="↩️ Restaurer la Sauvegarde d'Origine", 
            font=FONT_BOLD, 
            bg=BG_MAIN, 
            fg=ERROR_COLOR,
            activebackground=BG_ENTRY, 
            activeforeground=ERROR_COLOR,
            relief="flat", 
            padx=15, 
            pady=5,
            command=self.restore_original_file,
            state="disabled"
        )
        self.restore_var_btn.pack(side="right")

    # ==============================================================================
    # PROCESSUS DE SCAN ULTRA-RAPIDE AVEC RENDER TEMPS RÉEL ET STREAMING RPA
    # ==============================================================================
    def start_scan_thread(self):
        if self.is_scanning:
            return
            
        root_path = self.game_path_var.get().strip()
        if not root_path:
            messagebox.showwarning("Dossier manquant", "Veuillez d'abord sélectionner le dossier de votre jeu.")
            return
            
        if not os.path.isdir(root_path):
            messagebox.showerror("Dossier introuvable", "Le dossier spécifié n'existe pas ou est inaccessible.")
            return

        self.is_scanning = True
        self.scan_btn.configure(state="disabled", text="Recherche...")
        self.web_hub_btn.configure(state="disabled")
        self.launch_btn.configure(state="disabled")
        self.report_btn.configure(state="disabled")
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        self.found_files.clear()
        
        self.progress_bar.pack(side="right", fill="x", expand=False, padx=(10, 0))
        self.progress_bar.start(10)
        self.status_var.set("Analyse des fichiers...")

        scan_thread = threading.Thread(target=self.perform_scan, args=(root_path,))
        scan_thread.daemon = True
        scan_thread.start()

    def perform_scan(self, root_path):
        """
        Analyse le dossier de jeu en temps réel.
        Si l'option est cochée, elle indexe instantanément les fichiers contenus dans les archives RPA
        SANS les écrire sur le disque. Le serveur servira ces fichiers en streaming direct à la volée.
        La détection des offsets RPA-3.0 est déchiffrée via l'XOR de clé de sécurité d'origine.
        """
        target_extensions = set()
        if self.filter_video_var.get():
            target_extensions.update(self.extensions_video)
        if self.filter_image_var.get():
            target_extensions.update(self.extensions_image)
            
        if not target_extensions:
            self.after(0, lambda: self.finish_scan(error_msg="Veuillez cocher au moins une catégorie de médias."))
            return

        scanned_count = 0
        grouped_by_folder = {}
        ignore_dirs = {
            "node_modules", "venv", ".git", ".github", ".idea", ".vs", 
            "__pycache__", "build", "dist", "bin", "obj", "packages"
        }

        try:
            for dirpath, dirs, filenames in os.walk(root_path):
                dirs[:] = [d for d in dirs if d.lower() not in ignore_dirs]
                
                # Mise à jour continue et temps réel de l'état pour que l'utilisateur sache exactement ce qui se passe
                current_folder_name = Path(dirpath).name
                status_text = f"📂 Analyse du dossier : .../{current_folder_name}"
                self.after(0, lambda t=status_text: self.status_var.set(t))
                
                for filename in filenames:
                    file_path = Path(dirpath) / filename
                    ext = file_path.suffix.lower()
                    
                    # 1. CAS DU DOSSIER D'ARCHIVES RPA (Indexation virtuelle instantanée en mémoire)
                    if ext == ".rpa" and self.extract_rpa_var.get():
                        self.after(0, lambda f=filename: self.status_var.set(f"📦 Lecture virtuelle de l'archive : {f}..."))
                        try:
                            with open(file_path, "rb") as f_rpa:
                                header = f_rpa.readline().decode("utf-8", errors="ignore")
                                if header.startswith("RPA-3.0") or header.startswith("RPA-2.0"):
                                    parts = header.split()
                                    offset = int(parts[1], 16)
                                    key = int(parts[2], 16) if len(parts) > 2 else None
                                    
                                    f_rpa.seek(offset)
                                    compressed_index = f_rpa.read()
                                    decompressed_index = zlib.decompress(compressed_index)
                                    index = pickle.loads(decompressed_index)
                                    
                                    for inner_filename, data in index.items():
                                        inner_ext = Path(inner_filename).suffix.lower()
                                        if inner_ext in target_extensions:
                                            if not data:
                                                continue
                                            
                                            tup = data[0]
                                            raw_offset = tup[0]
                                            raw_len = tup[1]
                                            
                                            # DÉ-OBFUSCATION SÉCURISÉE XOR POUR LIRE LES BONS OFFSETS DE L'ARCHIVE !
                                            if key is not None:
                                                actual_offset = raw_offset ^ key
                                                actual_len = raw_len ^ key
                                            else:
                                                actual_offset = raw_offset
                                                actual_len = raw_len
                                                
                                            size_str = self.format_size_bytes(actual_len)
                                            
                                            # Construction de l'URL virtuelle de streaming
                                            virtual_path = f"rpa_stream?rpa_path={urllib.parse.quote(str(file_path.resolve()))}&offset={actual_offset}&length={actual_len}&ext={inner_ext}"
                                            
                                            file_info = {
                                                "name": f"[{filename}] {Path(inner_filename).name}",
                                                "ext": inner_ext,
                                                "size": size_str,
                                                "path": virtual_path
                                            }
                                            
                                            self.found_files.append(file_info)
                                            
                                            folder_label = f"📁 [Archive RPA] {filename}"
                                            if folder_label not in grouped_by_folder:
                                                grouped_by_folder[folder_label] = []
                                            grouped_by_folder[folder_label].append(file_info)
                                            
                        except Exception as e:
                            print(f"Erreur indexation RPA {filename}: {e}")
                            
                    # 2. FICHIER MULTIMÉDIA CLASSIQUE HORS ARCHIVE
                    elif ext in target_extensions:
                        size_str = "Inconnu"
                        try:
                            size_str = self.format_size_bytes(file_path.stat().st_size)
                        except OSError:
                            pass

                        file_info = {
                            "name": filename,
                            "ext": ext,
                            "size": size_str,
                            "path": str(file_path.resolve())
                        }
                        
                        self.found_files.append(file_info)
                        
                        folder_label = str(Path(dirpath).resolve())
                        if folder_label not in grouped_by_folder:
                            grouped_by_folder[folder_label] = []
                        grouped_by_folder[folder_label].append(file_info)
                        
                    scanned_count += 1
                    
            # Écriture du rapport texte d'analyse
            report_name = "liste_scenes_trouvees.txt"
            script_dir = Path(__file__).parent.resolve()
            report_path = script_dir / report_name
            
            with open(report_path, "w", encoding="utf-8") as report_file:
                report_file.write("=======================================================================\n")
                report_file.write("📄 LISTE DES ANIMATIONS ET SCÈNES TROUVÉES DANS LE JEU\n")
                report_file.write(f"Dossier analysé : {root_path}\n")
                report_file.write(f"Nombre total de fichiers trouvés : {len(self.found_files)}\n")
                report_file.write("=======================================================================\n\n")
                
                for folder in sorted(grouped_by_folder.keys()):
                    report_file.write(f"{folder}\n")
                    report_file.write("-" * 40 + "\n")
                    for f_info in sorted(grouped_by_folder[folder], key=lambda x: x["name"]):
                        if "rpa_stream" in f_info["path"]:
                            report_file.write(f"  └─ [Virtuel] {f_info['name']} ({f_info['size']})\n")
                        else:
                            report_file.write(f"  └─ {f_info['name']} ({f_info['size']})\n")
                    report_file.write("\n")

            self.after(0, lambda: self.finish_scan(success=True))
            
        except Exception as e:
            self.after(0, lambda err=str(e): self.finish_scan(error_msg=err))

    def finish_scan(self, success=False, error_msg=None):
        self.is_scanning = False
        self.progress_bar.stop()
        self.progress_bar.pack_forget()
        self.scan_btn.configure(state="normal", text="⚡ Trouver les Médias")
        
        if error_msg:
            self.status_var.set("Le scan a échoué.")
            messagebox.showerror("Erreur", error_msg)
            return

        if success:
            for file in self.found_files:
                self.tree.insert("", "end", values=(file["name"], file["ext"].upper(), file["size"], file["path"]))
                
            total_found = len(self.found_files)
            self.status_var.set(f"Scan instantané complété ! {total_found} fichiers découverts.")
            
            self.web_hub_btn.configure(state="normal")
            self.launch_btn.configure(state="normal")
            self.report_btn.configure(state="normal")
            
            messagebox.showinfo(
                "Scan Réussi !",
                f"Indexation complétée en temps record !\n\n"
                f"• {total_found} animations et cinématiques listées.\n"
                f"• Streaming RPA actif : ZÉRO copie disque, vitesse maximale !\n\n"
                f"💡 Lancez le diaporama avec le bouton bleu en bas de l'application !"
            )

    # ==============================================================================
    # PROCESSUS DE DÉTECTION ET D'ÉDITION DES VARIABLES DE STATISTIQUES (scripts .rpy)
    # ==============================================================================
    def start_scan_variables_thread(self):
        if self.is_scanning_vars:
            return
            
        root_path = self.game_path_var.get().strip()
        if not root_path:
            messagebox.showwarning("Dossier manquant", "Veuillez d'abord sélectionner le dossier de votre jeu dans le premier onglet.")
            return
            
        self.is_scanning_vars = True
        self.scan_vars_btn.configure(state="disabled", text="Détection des variables...")
        
        for item in self.tree_vars.get_children():
            self.tree_vars.delete(item)
        self.found_variables.clear()
        
        self.progress_bar.pack(side="right", fill="x", expand=False, padx=(10, 0))
        self.progress_bar.start(10)
        self.status_var.set("Analyse des scripts .rpy en arrière-plan...")

        scan_thread = threading.Thread(target=self.perform_variables_scan, args=(root_path,))
        scan_thread.daemon = True
        scan_thread.start()

    def perform_variables_scan(self, root_path):
        ignore_dirs = {"node_modules", "venv", ".git", ".github", "__pycache__"}
        pattern = re.compile(r'^\s*(default|define|\$)\s+([a-zA-Z_][a-zA-Z0-9_\.]*)\s*=\s*(.+)$')
        
        try:
            for dirpath, dirs, filenames in os.walk(root_path):
                dirs[:] = [d for d in dirs if d.lower() not in ignore_dirs]
                
                # Progression temps réel visuelle
                current_folder_name = Path(dirpath).name
                self.after(0, lambda t=current_folder_name: self.status_var.set(f"🔍 Analyse des scripts dans : .../{t}"))
                
                for filename in filenames:
                    if filename.lower().endswith(".rpy"):
                        file_path = Path(dirpath) / filename
                        
                        lines = []
                        try:
                            with open(file_path, "r", encoding="utf-8") as f:
                                lines = f.readlines()
                        except UnicodeDecodeError:
                            try:
                                with open(file_path, "r", encoding="latin-1") as f:
                                    lines = f.readlines()
                            except Exception:
                                continue
                        
                        for idx, line in enumerate(lines):
                            match = pattern.match(line)
                            if match:
                                var_name = match.group(2)
                                raw_val = match.group(3).strip()
                                
                                var_type = "Inconnu"
                                if raw_val in ("True", "False"):
                                    var_type = "Booléen"
                                elif re.match(r'^-?\d+(\.\d+)?$', raw_val):
                                    var_type = "Nombre"
                                elif (raw_val.startswith('"') and raw_val.endswith('"')) or (raw_val.startswith("'") and raw_val.endswith("'")):
                                    var_type = "Texte"
                                else:
                                    continue
                                
                                self.found_variables.append({
                                    "name": var_name,
                                    "value": raw_val,
                                    "type": var_type,
                                    "file": str(file_path.resolve()),
                                    "line_num": idx + 1,
                                    "original_line": line
                                })

            self.after(0, lambda: self.finish_variables_scan(success=True))
        except Exception as e:
            self.after(0, lambda err=str(e): self.finish_variables_scan(error_msg=err))

    def finish_variables_scan(self, success=False, error_msg=None):
        self.is_scanning_vars = False
        self.progress_bar.stop()
        self.progress_bar.pack_forget()
        self.scan_vars_btn.configure(state="normal", text="🔍 Détecter les Variables Modifiables dans les Scripts")
        
        if error_msg:
            self.status_var.set("Échec de la recherche de variables.")
            messagebox.showerror("Erreur", f"Erreur lors du scan : {error_msg}")
            return
            
        if success:
            for idx, var in enumerate(self.found_variables):
                file_rel = Path(var["file"]).name
                self.tree_vars.insert("", "end", values=(var["name"], var["value"], var["type"], file_rel, var["line_num"]), iid=str(idx))
                
            self.status_var.set(f"Scan des variables complété ! {len(self.found_variables)} élements trouvés.")
            messagebox.showinfo("Scan terminé !", f"{len(self.found_variables)} variables de stats ont été trouvées !")

    def on_variable_selected(self, event):
        selected = self.tree_vars.selection()
        if not selected:
            self.reset_edit_panel()
            return
            
        self.selected_var_index = int(selected[0])
        var_data = self.found_variables[self.selected_var_index]
        
        self.active_var_label.configure(text=f"Modifier {var_data['name']} :", fg=FG_TEXT)
        self.var_entry_val.set(var_data["value"])
        
        self.var_entry.configure(state="normal")
        self.save_var_btn.configure(state="normal")
        
        backup_path = Path(var_data["file"]).with_suffix(Path(var_data["file"]).suffix + ".original_backup")
        if backup_path.exists():
            self.restore_var_btn.configure(state="normal")
        else:
            self.restore_var_btn.configure(state="disabled")

    def reset_edit_panel(self):
        self.selected_var_index = -1
        self.active_var_label.configure(text="Aucune variable sélectionnée. Sélectionnez-en une ci-dessus.", fg=FG_MUTED)
        self.var_entry_val.set("")
        self.var_entry.configure(state="disabled")
        self.save_var_btn.configure(state="disabled")
        self.restore_var_btn.configure(state="disabled")

    def save_variable_modification(self):
        if self.selected_var_index == -1:
            return
            
        new_val = self.var_entry_val.get().strip()
        if not new_val:
            messagebox.showwarning("Valeur manquante", "Veuillez spécifier une valeur.")
            return
            
        var_data = self.found_variables[self.selected_var_index]
        file_path = Path(var_data["file"])
        line_num = var_data["line_num"]
        
        backup_path = file_path.with_suffix(file_path.suffix + ".original_backup")
        if not backup_path.exists():
            try:
                shutil.copy2(file_path, backup_path)
            except Exception as e:
                messagebox.showerror("Erreur de sauvegarde", f"Impossible de créer le backup de secours : {str(e)}")
                return

        try:
            lines = []
            encoding_used = "utf-8"
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    lines = f.readlines()
            except UnicodeDecodeError:
                encoding_used = "latin-1"
                with open(file_path, "r", encoding="latin-1") as f:
                    lines = f.readlines()

            original_line = lines[line_num - 1]
            parts = original_line.split('=', 1)
            if len(parts) == 2:
                comment_part = ""
                comment_split = parts[1].split('#', 1)
                if len(comment_split) == 2:
                    comment_part = " #" + comment_split[1]
                
                new_line = parts[0] + "= " + new_val + comment_part + "\n"
                lines[line_num - 1] = new_line
                
                with open(file_path, "w", encoding=encoding_used) as f:
                    f.writelines(lines)
                
                # Supprimer le cache compilé .rpyc associé
                rpyc_path = file_path.with_suffix(".rpyc")
                if rpyc_path.exists():
                    os.remove(rpyc_path)

                self.found_variables[self.selected_var_index]["value"] = new_val
                self.tree_vars.set(str(self.selected_var_index), column="var_value", value=new_val)
                
                self.status_var.set(f"Variable '{var_data['name']}' enregistrée !")
                self.restore_var_btn.configure(state="normal")
                
                messagebox.showinfo("Succès", f"Variable '{var_data['name']}' modifiée par '{new_val}'. Cache compilé supprimé !")
                
        except Exception as e:
            messagebox.showerror("Erreur d'écriture", str(e))

    def restore_original_file(self):
        if self.selected_var_index == -1:
            return
            
        var_data = self.found_variables[self.selected_var_index]
        file_path = Path(var_data["file"])
        backup_path = file_path.with_suffix(file_path.suffix + ".original_backup")
        
        if not backup_path.exists():
            messagebox.showwarning("Restauration impossible", "Aucun backup original détecté.")
            return
            
        if messagebox.askyesno("Restaurer l'origine ?", "Voulez-vous restaurer le fichier script dans son état d'origine ?"):
            try:
                shutil.copy2(backup_path, file_path)
                os.remove(backup_path)
                
                rpyc_path = file_path.with_suffix(".rpyc")
                if rpyc_path.exists():
                    os.remove(rpyc_path)
                
                self.status_var.set("Fichier restauré d'origine.")
                messagebox.showinfo("Restauration réussie", "Fichier script restauré ! Veuillez réanalyser les variables pour rafraîchir les valeurs.")
                self.reset_edit_panel()
                
            except Exception as e:
                messagebox.showerror("Erreur", str(e))

    def browse_folder(self):
        folder_selected = filedialog.askdirectory()
        if folder_selected:
            self.game_path_var.set(folder_selected.replace("\\", "/"))

    def open_web_hub(self):
        import webbrowser
        url = f"http://127.0.0.1:{self.server_port}"
        webbrowser.open(url)

    def launch_selected_file(self):
        selected_item = self.tree.selection()
        if not selected_item:
            return
            
        item_values = self.tree.item(selected_item[0], "values")
        if not item_values or len(item_values) < 4:
            return
            
        file_path = item_values[3]
        
        if file_path.startswith("rpa_stream"):
            import webbrowser
            import urllib.parse
            url = f"http://127.0.0.1:{self.server_port}/?file={urllib.parse.quote(file_path)}"
            webbrowser.open(url)
        else:
            try:
                os.startfile(file_path)
            except Exception as e:
                messagebox.showerror("Erreur de lancement", f"Impossible d'ouvrir le fichier : {str(e)}")

    def open_report_file(self):
        report_name = "liste_scenes_trouvees.txt"
        script_dir = Path(__file__).parent.resolve()
        report_path = script_dir / report_name
        
        if report_path.exists():
            try:
                os.startfile(str(report_path))
            except Exception as e:
                messagebox.showerror("Erreur", f"Impossible d'ouvrir le rapport : {str(e)}")
        else:
            messagebox.showwarning("Rapport introuvable", "Le fichier de rapport n'a pas encore été généré. Veuillez d'abord effectuer un scan.")

# ==============================================================================
# ENTRÉE
# ==============================================================================
if __name__ == "__main__":
    app = GameMediaScannerApp()
    app.mainloop()
