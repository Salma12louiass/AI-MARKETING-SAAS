from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import uuid
import os
import uvicorn
from pathlib import Path
import json

# Configuration
API_URL = "http://localhost:8003/api/v1"
OUTPUT_DIR = Path("./web_outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

app = FastAPI(title="VoiceGen Web Interface", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== HTML INTERFACE ====================
HTML_PAGE = """
<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>VoiceGen - Studio Audio IA</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        
        h1 {
            text-align: center;
            color: white;
            margin-bottom: 10px;
            font-size: 2.5rem;
        }
        
        .subtitle {
            text-align: center;
            color: #888;
            margin-bottom: 40px;
        }
        
        .tabs {
            display: flex;
            gap: 10px;
            margin-bottom: 30px;
            flex-wrap: wrap;
        }
        
        .tab-btn {
            padding: 12px 24px;
            background: rgba(255,255,255,0.1);
            border: none;
            border-radius: 30px;
            color: white;
            cursor: pointer;
            font-size: 16px;
            transition: all 0.3s;
        }
        
        .tab-btn.active {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            box-shadow: 0 4px 15px rgba(102,126,234,0.4);
        }
        
        .tab-btn:hover {
            background: rgba(255,255,255,0.2);
        }
        
        .tab-content {
            display: none;
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            border-radius: 20px;
            padding: 30px;
            margin-top: 20px;
        }
        
        .tab-content.active {
            display: block;
            animation: fadeIn 0.5s;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .card {
            background: white;
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 20px;
        }
        
        .card-title {
            font-size: 18px;
            font-weight: 600;
            margin-bottom: 15px;
            color: #333;
            border-left: 4px solid #667eea;
            padding-left: 12px;
        }
        
        textarea, select, input {
            width: 100%;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-size: 14px;
            margin-bottom: 15px;
            font-family: inherit;
        }
        
        textarea:focus, select:focus, input:focus {
            outline: none;
            border-color: #667eea;
        }
        
        button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 30px;
            cursor: pointer;
            font-size: 16px;
            font-weight: 600;
            transition: transform 0.2s;
        }
        
        button:hover {
            transform: scale(1.02);
        }
        
        button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }
        
        .audio-player {
            background: #f5f5f5;
            border-radius: 12px;
            padding: 15px;
            margin-top: 20px;
        }
        
        .result-box {
            background: #f8f9fa;
            border-radius: 12px;
            padding: 20px;
            margin-top: 20px;
            max-height: 300px;
            overflow: auto;
        }
        
        .voice-list {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }
        
        .voice-card {
            background: white;
            border-radius: 12px;
            padding: 15px;
            cursor: pointer;
            transition: all 0.3s;
            border: 2px solid transparent;
        }
        
        .voice-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }
        
        .voice-card.selected {
            border-color: #667eea;
            background: #f0f0ff;
        }
        
        .voice-name {
            font-weight: 600;
            margin-bottom: 5px;
        }
        
        .voice-lang {
            font-size: 12px;
            color: #666;
        }
        
        .status {
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: #333;
            color: white;
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 12px;
        }
        
        .grid-2 {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }
        
        .upload-zone {
            border: 2px dashed #ccc;
            border-radius: 16px;
            padding: 30px;
            text-align: center;
            cursor: pointer;
            transition: all 0.3s;
            margin-bottom: 20px;
        }
        
        .upload-zone:hover {
            border-color: #667eea;
            background: #f0f0ff;
        }
        
        @media (max-width: 768px) {
            .grid-2 {
                grid-template-columns: 1fr;
            }
            .tabs {
                justify-content: center;
            }
        }
        
        .loading {
            display: inline-block;
            width: 20px;
            height: 20px;
            border: 2px solid #fff;
            border-radius: 50%;
            border-top-color: transparent;
            animation: spin 1s linear infinite;
            margin-left: 10px;
        }
        
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
        
        .badge {
            background: #667eea;
            color: white;
            padding: 4px 8px;
            border-radius: 12px;
            font-size: 11px;
            margin-left: 8px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎙️ VoiceGen Studio</h1>
        <p class="subtitle">Génération, clonage vocal, transcription et nettoyage audio par IA</p>
        
        <div class="tabs">
            <button class="tab-btn active" onclick="switchTab('tts')">🔊 Text-to-Speech</button>
            <button class="tab-btn" onclick="switchTab('clone')">🎭 Clonage Vocal</button>
            <button class="tab-btn" onclick="switchTab('stt')">🎤 Speech-to-Text</button>
            <button class="tab-btn" onclick="switchTab('clean')">🧹 Nettoyage Audio</button>
            <button class="tab-btn" onclick="switchTab('voices')">🎚️ Voix</button>
        </div>
        
        <!-- TTS TAB -->
        <div id="tts-tab" class="tab-content active">
            <div class="card">
                <div class="card-title">🔊 Générer de la voix à partir de texte</div>
                <textarea id="tts-text" rows="4" placeholder="Entrez votre texte ici...">Bonjour, ceci est un test de synthèse vocale. Notre service voice-gen est maintenant opérationnel.</textarea>
                
                <div class="grid-2">
                    <div>
                        <label>🎤 Langue</label>
                        <select id="tts-lang">
                            <option value="Français">Français</option>
                            <option value="English">English</option>
                            <option value="Arabic">العربية</option>
                        </select>
                    </div>
                    <div>
                        <label>🎭 Voix</label>
                        <select id="tts-voice"></select>
                    </div>
                </div>
                
                <button onclick="generateSpeech()">🔊 Générer l'audio</button>
                
                <div id="tts-result" class="result-box" style="display:none;">
                    <div class="audio-player">
                        <audio id="tts-audio" controls style="width:100%"></audio>
                        <button onclick="downloadAudio('tts')" style="margin-top:10px; width:100%">📥 Télécharger MP3</button>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- CLONE TAB -->
        <div id="clone-tab" class="tab-content">
            <div class="card">
                <div class="card-title">🎭 Clonage Vocal</div>
                <p style="color:#666; margin-bottom:15px;">Uploader un fichier audio de votre voix (5-10 secondes) pour la cloner</p>
                
                <div class="upload-zone" id="clone-zone" onclick="document.getElementById('clone-file').click()">
                    <div style="font-size:48px; margin-bottom:10px;">🎤</div>
                    <div>Cliquez ou glissez un fichier audio</div>
                    <div style="font-size:12px; color:#999;">WAV, MP3, M4A, OGG - Minimum 3 secondes</div>
                </div>
                <input type="file" id="clone-file" accept="audio/*" style="display:none" onchange="uploadVoice()">
                
                <div id="clone-list" style="margin-top:20px;"></div>
                
                <div id="clone-text-area" style="display:none; margin-top:20px;">
                    <textarea id="clone-text" rows="3" placeholder="Entrez le texte à générer avec votre voix clonée...">Bonjour, ceci est ma voix clonée qui parle !</textarea>
                    <button onclick="generateClone()">🎭 Générer avec ma voix</button>
                </div>
                
                <div id="clone-result" class="result-box" style="display:none;">
                    <div class="audio-player">
                        <audio id="clone-audio" controls style="width:100%"></audio>
                        <button onclick="downloadAudio('clone')" style="margin-top:10px; width:100%">📥 Télécharger WAV</button>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- STT TAB -->
        <div id="stt-tab" class="tab-content">
            <div class="card">
                <div class="card-title">🎤 Transcrire l'audio en texte</div>
                
                <div class="grid-2">
                    <div>
                        <label>📁 Upload fichier</label>
                        <input type="file" id="stt-file" accept="audio/*">
                        <button onclick="uploadAndTranscribe()" style="margin-top:10px; width:100%">🎤 Transcrire</button>
                    </div>
                    <div>
                        <label>🎙️ Ou enregistrer</label>
                        <button id="record-btn" onmousedown="startRecording()" onmouseup="stopRecording()" style="width:100%">🎙️ Appuyez pour parler</button>
                        <p style="font-size:12px; color:#666; margin-top:5px;">Maintenez enfoncé pour enregistrer</p>
                    </div>
                </div>
                
                <div id="stt-result" class="result-box" style="display:none;">
                    <div class="card-title" style="margin-top:0;">📝 Transcription</div>
                    <p id="stt-text"></p>
                    <button onclick="copyText('stt-text')">📋 Copier</button>
                </div>
            </div>
        </div>
        
        <!-- CLEAN TAB -->
        <div id="clean-tab" class="tab-content">
            <div class="card">
                <div class="card-title">🧹 Nettoyer l'audio (supprimer bruit et écho)</div>
                
                <div class="upload-zone" onclick="document.getElementById('clean-file').click()">
                    <div style="font-size:48px; margin-bottom:10px;">📤</div>
                    <div>Cliquez ou glissez un fichier audio à nettoyer</div>
                </div>
                <input type="file" id="clean-file" accept="audio/*" style="display:none" onchange="previewClean()">
                
                <div id="clean-preview" style="display:none; margin-top:20px;">
                    <div class="grid-2">
                        <div>
                            <label>🎯 Intensité</label>
                            <select id="clean-strength">
                                <option value="light">🟢 Léger</option>
                                <option value="medium" selected>🟡 Moyen</option>
                                <option value="strong">🟠 Fort</option>
                                <option value="extreme">🔴 Extrême</option>
                            </select>
                        </div>
                    </div>
                    <button onclick="cleanAudio()" style="margin-top:10px; width:100%">🧹 Nettoyer l'audio</button>
                </div>
                
                <div id="clean-result" class="result-box" style="display:none;">
                    <div class="grid-2">
                        <div>
                            <label>🔊 Original</label>
                            <audio id="clean-original" controls style="width:100%"></audio>
                        </div>
                        <div>
                            <label>✨ Nettoyé</label>
                            <audio id="clean-audio" controls style="width:100%"></audio>
                        </div>
                    </div>
                    <button onclick="downloadAudio('clean')" style="margin-top:10px; width:100%">📥 Télécharger audio nettoyé</button>
                </div>
            </div>
        </div>
        
        <!-- VOICES TAB -->
        <div id="voices-tab" class="tab-content">
            <div class="card">
                <div class="card-title">🎚️ Voix disponibles</div>
                <div id="voices-list" class="voice-list"></div>
            </div>
        </div>
    </div>
    
    <div class="status" id="status">🟢 Prêt</div>
    
    <script>
        let mediaRecorder = null;
        let audioChunks = [];
        let currentAudioBlob = null;
        let currentCleanedBlob = null;
        let currentCloneBlob = null;
        let currentVoiceId = null;
        
        async function switchTab(tab) {
            document.querySelectorAll('.tab-content').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
            document.getElementById(`${tab}-tab`).classList.add('active');
            event.target.classList.add('active');
            
            if (tab === 'voices') loadVoices();
            if (tab === 'clone') loadClonedVoices();
        }
        
        async function loadVoices() {
            try {
                const response = await fetch('/api/local/voices');
                const data = await response.json();
                
                const container = document.getElementById('voices-list');
                container.innerHTML = '';
                
                for (const [lang, voices] of Object.entries(data)) {
                    const langDiv = document.createElement('div');
                    langDiv.innerHTML = `<h3 style="margin-top:20px">🌍 ${lang}</h3>`;
                    container.appendChild(langDiv);
                    
                    const voicesDiv = document.createElement('div');
                    voicesDiv.className = 'voice-list';
                    
                    for (const voice of voices) {
                        const card = document.createElement('div');
                        card.className = 'voice-card';
                        card.onclick = () => {
                            document.getElementById('tts-lang').value = lang;
                            updateVoices(lang);
                            document.getElementById('tts-voice').value = voice.id;
                            switchTab('tts');
                        };
                        card.innerHTML = `
                            <div class="voice-name">${voice.name}</div>
                            <div class="voice-lang">${lang} - ${voice.gender === 'female' ? '👩 Femme' : '👨 Homme'}</div>
                        `;
                        voicesDiv.appendChild(card);
                    }
                    container.appendChild(voicesDiv);
                }
            } catch (error) {
                console.error('Erreur chargement voix:', error);
            }
        }
        
        async function updateVoices(lang) {
            try {
                const response = await fetch('/api/local/voices');
                const data = await response.json();
                const voices = data[lang] || [];
                const select = document.getElementById('tts-voice');
                select.innerHTML = '';
                for (const voice of voices) {
                    const option = document.createElement('option');
                    option.value = voice.id;
                    option.textContent = `${voice.name} (${voice.gender === 'female' ? '👩 Femme' : '👨 Homme'})`;
                    select.appendChild(option);
                }
            } catch (error) {
                console.error('Erreur mise à jour voix:', error);
            }
        }
        
        async function loadClonedVoices() {
            try {
                const response = await fetch('/api/local/clone/list');
                const voices = await response.json();
                const container = document.getElementById('clone-list');
                
                if (!voices || voices.length === 0) {
                    container.innerHTML = '<p style="color:#666;">Aucune voix clonée. Uploadez votre voix ci-dessus.</p>';
                    document.getElementById('clone-text-area').style.display = 'none';
                    return;
                }
                
                container.innerHTML = '<h4>🎤 Mes voix clonées :</h4>';
                voices.forEach(voice => {
                    const btn = document.createElement('button');
                    btn.textContent = voice.name;
                    btn.style.margin = '5px';
                    btn.style.padding = '8px 16px';
                    btn.style.fontSize = '14px';
                    btn.onclick = () => {
                        currentVoiceId = voice.id;
                        document.getElementById('clone-text-area').style.display = 'block';
                        document.querySelectorAll('#clone-list button').forEach(b => b.style.opacity = '0.6');
                        btn.style.opacity = '1';
                        setStatus(`✅ Voix sélectionnée: ${voice.name}`);
                    };
                    container.appendChild(btn);
                });
            } catch (error) {
                console.error('Erreur chargement voix clonées:', error);
            }
        }
        
        async function uploadVoice() {
            const file = document.getElementById('clone-file').files[0];
            if (!file) return;
            
            setStatus('Upload et clonage en cours...', true);
            
            const formData = new FormData();
            formData.append('file', file);
            
            try {
                const response = await fetch('/api/local/clone/upload', {
                    method: 'POST',
                    body: formData
                });
                
                if (response.ok) {
                    const data = await response.json();
                    setStatus('✅ Voix clonée avec succès !');
                    loadClonedVoices();
                    alert('Voix clonée avec succès ! Vous pouvez maintenant générer du texte avec votre voix.');
                } else {
                    setStatus('❌ Erreur lors du clonage', true);
                }
            } catch (error) {
                setStatus('❌ Erreur: ' + error.message, true);
            }
        }
        
        async function generateClone() {
            const text = document.getElementById('clone-text').value;
            if (!text.trim()) {
                alert('Veuillez entrer du texte');
                return;
            }
            if (!currentVoiceId) {
                alert('Veuillez sélectionner une voix clonée');
                return;
            }
            
            setStatus('Génération avec voix clonée...', true);
            
            try {
                const response = await fetch('/api/local/clone/generate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text: text, voice_id: currentVoiceId })
                });
                
                if (response.ok) {
                    currentCloneBlob = await response.blob();
                    const url = URL.createObjectURL(currentCloneBlob);
                    document.getElementById('clone-audio').src = url;
                    document.getElementById('clone-result').style.display = 'block';
                    setStatus('✅ Audio généré avec votre voix !');
                } else {
                    setStatus('❌ Erreur', true);
                }
            } catch (error) {
                setStatus('❌ Erreur: ' + error.message, true);
            }
        }
        
        async function generateSpeech() {
            const text = document.getElementById('tts-text').value;
            const voice = document.getElementById('tts-voice').value;
            
            if (!text.trim()) {
                alert('Veuillez entrer du texte');
                return;
            }
            
            setStatus('Génération en cours...', true);
            
            try {
                const response = await fetch('/api/local/tts/generate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ text, voice })
                });
                
                if (response.ok) {
                    currentAudioBlob = await response.blob();
                    const url = URL.createObjectURL(currentAudioBlob);
                    document.getElementById('tts-audio').src = url;
                    document.getElementById('tts-result').style.display = 'block';
                    setStatus('✅ Audio généré');
                } else {
                    setStatus('❌ Erreur', true);
                }
            } catch (error) {
                setStatus('❌ Erreur: ' + error.message, true);
            }
        }
        
        async function uploadAndTranscribe() {
            const file = document.getElementById('stt-file').files[0];
            if (!file) {
                alert('Veuillez sélectionner un fichier');
                return;
            }
            
            setStatus('Transcription en cours...', true);
            
            const formData = new FormData();
            formData.append('file', file);
            
            try {
                const response = await fetch('/api/local/stt/transcribe', {
                    method: 'POST',
                    body: formData
                });
                
                if (response.ok) {
                    const data = await response.json();
                    document.getElementById('stt-text').innerText = data.transcript || data.text;
                    document.getElementById('stt-result').style.display = 'block';
                    setStatus('✅ Transcription terminée');
                } else {
                    setStatus('❌ Erreur', true);
                }
            } catch (error) {
                setStatus('❌ Erreur: ' + error.message, true);
            }
        }
        
        function previewClean() {
            const file = document.getElementById('clean-file').files[0];
            if (file) {
                document.getElementById('clean-preview').style.display = 'block';
                const url = URL.createObjectURL(file);
                document.getElementById('clean-original').src = url;
            }
        }
        
        async function cleanAudio() {
            const file = document.getElementById('clean-file').files[0];
            if (!file) {
                alert('Veuillez sélectionner un fichier');
                return;
            }
            
            const strength = document.getElementById('clean-strength').value;
            setStatus('Nettoyage en cours...', true);
            
            const formData = new FormData();
            formData.append('file', file);
            
            try {
                const response = await fetch(`/api/local/speech-to-speech/clean?strength=${strength}`, {
                    method: 'POST',
                    body: formData
                });
                
                if (response.ok) {
                    currentCleanedBlob = await response.blob();
                    const url = URL.createObjectURL(currentCleanedBlob);
                    document.getElementById('clean-audio').src = url;
                    document.getElementById('clean-result').style.display = 'block';
                    setStatus('✅ Nettoyage terminé');
                } else {
                    setStatus('❌ Erreur', true);
                }
            } catch (error) {
                setStatus('❌ Erreur: ' + error.message, true);
            }
        }
        
        async function startRecording() {
            audioChunks = [];
            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
                mediaRecorder = new MediaRecorder(stream);
                
                mediaRecorder.ondataavailable = (event) => {
                    if (event.data.size > 0) audioChunks.push(event.data);
                };
                
                mediaRecorder.onstop = async () => {
                    const blob = new Blob(audioChunks, { type: 'audio/webm' });
                    const formData = new FormData();
                    formData.append('file', blob, 'recording.webm');
                    
                    setStatus('Transcription...', true);
                    
                    try {
                        const response = await fetch('/api/local/stt/transcribe', {
                            method: 'POST',
                            body: formData
                        });
                        
                        if (response.ok) {
                            const data = await response.json();
                            document.getElementById('stt-text').innerText = data.transcript || data.text;
                            document.getElementById('stt-result').style.display = 'block';
                            setStatus('✅ Transcription terminée');
                        }
                    } catch (error) {
                        setStatus('❌ Erreur', true);
                    }
                    
                    stream.getTracks().forEach(track => track.stop());
                };
                
                mediaRecorder.start();
                document.getElementById('record-btn').style.background = '#f44336';
                setStatus('🔴 Enregistrement...');
            } catch (error) {
                setStatus('❌ Erreur microphone: ' + error.message, true);
            }
        }
        
        function stopRecording() {
            if (mediaRecorder && mediaRecorder.state === 'recording') {
                mediaRecorder.stop();
                document.getElementById('record-btn').style.background = '';
                setStatus('🟢 Traitement...');
            }
        }
        
        function downloadAudio(type) {
            if (type === 'tts' && currentAudioBlob) {
                const url = URL.createObjectURL(currentAudioBlob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'generated_speech.mp3';
                a.click();
                URL.revokeObjectURL(url);
            } else if (type === 'clean' && currentCleanedBlob) {
                const url = URL.createObjectURL(currentCleanedBlob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'cleaned_audio.wav';
                a.click();
                URL.revokeObjectURL(url);
            } else if (type === 'clone' && currentCloneBlob) {
                const url = URL.createObjectURL(currentCloneBlob);
                const a = document.createElement('a');
                a.href = url;
                a.download = 'cloned_voice.wav';
                a.click();
                URL.revokeObjectURL(url);
            }
        }
        
        function copyText(elementId) {
            const text = document.getElementById(elementId).innerText;
            navigator.clipboard.writeText(text);
            alert('Texte copié !');
        }
        
        function setStatus(msg, isLoading = false) {
            const statusDiv = document.getElementById('status');
            statusDiv.innerHTML = isLoading ? `${msg} <span class="loading"></span>` : msg;
        }
        
        // Initialisation
        updateVoices('Français');
        loadVoices();
    </script>
</body>
</html>
"""

# ==================== PROXYS ====================

@app.get("/", response_class=HTMLResponse)
async def get_interface():
    return HTML_PAGE

@app.get("/api/local/voices")
async def get_local_voices():
    try:
        response = requests.get(f"{API_URL}/voices", timeout=5)
        return response.json()
    except Exception as e:
        return {"Français": [{"id": "fr-FR-DeniseNeural", "name": "Denise", "gender": "female"}]}

@app.post("/api/local/tts/generate")
async def generate_speech(data: dict):
    response = requests.post(f"{API_URL}/generate", json=data)
    return Response(content=response.content, media_type="audio/mpeg")

@app.get("/api/local/clone/list")
async def get_cloned_voices():
    try:
        response = requests.get(f"{API_URL}/clone/list", timeout=5)
        return response.json()
    except Exception as e:
        return []

@app.post("/api/local/clone/upload")
async def upload_voice(file: UploadFile = File(...)):
    content = await file.read()
    files = {"file": (file.filename, content, file.content_type)}
    response = requests.post(f"{API_URL}/clone/upload", files=files)
    return response.json()

@app.post("/api/local/clone/generate")
async def clone_generate(data: dict):
    response = requests.post(f"{API_URL}/clone/generate", json=data)
    return Response(content=response.content, media_type="audio/wav")

@app.post("/api/local/stt/transcribe")
async def transcribe(file: UploadFile = File(...)):
    content = await file.read()
    files = {"file": (file.filename, content, file.content_type)}
    response = requests.post(f"{API_URL}/transcribe", files=files)
    return response.json()

@app.post("/api/local/speech-to-speech/clean")
async def clean_audio(file: UploadFile = File(...), strength: str = "medium"):
    content = await file.read()
    files = {"file": (file.filename, content, file.content_type)}
    response = requests.post(f"{API_URL}/clean?strength={strength}", files=files)
    return Response(content=response.content, media_type="audio/wav")

# ==================== MAIN ====================
if __name__ == "__main__":
    print("=" * 50)
    print("🎙️ VoiceGen Web Interface")
    print("=" * 50)
    print("✅ Text-to-Speech (voix par défaut)")
    print("✅ Clonage vocal (upload votre voix)")
    print("✅ Speech-to-Text (Whisper)")
    print("✅ Nettoyage audio (DeepFilterNet + FFmpeg)")
    print("=" * 50)
    print("🌐 Ouvrez: http://localhost:8502")
    print("=" * 50)
    uvicorn.run(app, host="0.0.0.0", port=8502)