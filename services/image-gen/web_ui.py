from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import uvicorn
import requests
import base64

app = FastAPI()

# Template HTML
html_content = """
<!DOCTYPE html>
<html>
<head>
    <title>AI Image Generator</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 { color: #333; }
        input, textarea, select {
            width: 100%;
            padding: 10px;
            margin: 10px 0;
            border: 1px solid #ddd;
            border-radius: 5px;
        }
        button {
            background: #4CAF50;
            color: white;
            padding: 12px 30px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
        }
        button:hover { background: #45a049; }
        .image-container {
            margin-top: 30px;
            text-align: center;
        }
        img {
            max-width: 100%;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.2);
        }
        .loading {
            display: none;
            color: #666;
            margin: 20px;
        }
        .info {
            margin-top: 10px;
            color: #666;
            font-size: 14px;
        }
    </style>
    <script>
        async function generateImage() {
            const prompt = document.getElementById('prompt').value;
            const model = document.getElementById('model').value;
            const size = document.getElementById('size').value;
            
            if (!prompt) {
                alert('Veuillez entrer un prompt');
                return;
            }
            
            document.getElementById('loading').style.display = 'block';
            document.getElementById('result').style.display = 'none';
            
            try {
                const response = await fetch('/generate', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ prompt, model, size })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    document.getElementById('generated-image').src = data.image_url;
                    document.getElementById('time').innerText = data.generation_time_ms;
                    document.getElementById('result').style.display = 'block';
                } else {
                    alert('Erreur: ' + data.error);
                }
            } catch (error) {
                alert('Erreur: ' + error);
            } finally {
                document.getElementById('loading').style.display = 'none';
            }
        }
    </script>
</head>
<body>
    <div class="container">
        <h1>🎨 AI Image Generator</h1>
        
        <div>
            <label>Prompt:</label>
            <textarea id="prompt" rows="3" placeholder="Décrivez l'image que vous voulez générer..."></textarea>
            
            <label>Modèle:</label>
            <select id="model">
                <option value="stable-diffusion-1.5">Stable Diffusion 1.5 (Rapide)</option>
                <option value="stable-diffusion-2.1">Stable Diffusion 2.1 (Qualité)</option>
                <option value="sdxl">SDXL (Haute qualité, lent)</option>
            </select>
            
            <label>Taille:</label>
            <select id="size">
                <option value="512x512">512x512 (Rapide)</option>
                <option value="768x768">768x768 (Moyen)</option>
                <option value="1024x1024">1024x1024 (Lent)</option>
            </select>
            
            <button onclick="generateImage()">Générer l'image</button>
            
            <div id="loading" class="loading">
                ⏳ Génération en cours... (30-60 secondes)
            </div>
            
            <div id="result" class="image-container" style="display:none;">
                <img id="generated-image" alt="Generated Image">
                <div class="info">
                    ⏱️ Généré en <span id="time"></span> ms
                </div>
            </div>
        </div>
    </div>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTMLResponse(content=html_content)

@app.post("/generate")
async def generate(request: dict):
    prompt = request.get("prompt")
    model = request.get("model", "stable-diffusion-1.5")
    size = request.get("size", "512x512")
    
    # Appeler ton service
    response = requests.post(
        "http://localhost:8002/api/v1/generate/image",
        json={
            "prompt": prompt,
            "model": model,
            "size": size,
            "num_inference_steps": 20,
            "guidance_scale": 7.5
        }
    )
    
    data = response.json()
    
    return {
        "success": True,
        "image_url": f"data:image/png;base64,{data['image_base64']}",
        "generation_time_ms": data['generation_time_ms']
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8003)