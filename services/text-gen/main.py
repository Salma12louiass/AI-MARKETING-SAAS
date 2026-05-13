"""
AI Marketing Text Generation Service
FastAPI service for AI-powered text generation
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Create FastAPI app
app = FastAPI(
    title="AI Marketing Text Generation Service",
    description="Generate marketing content with AI",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "service": "Text Generation Service",
        "status": "running",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.post("/generate")
async def generate_text(prompt: str, max_tokens: int = 500):
    """
    Generate text from prompt (Mock version for now)
    """
    return {
        "text": f"Generated content based on: {prompt}",
        "model": "mock-model-v1",
        "tokens": max_tokens
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
