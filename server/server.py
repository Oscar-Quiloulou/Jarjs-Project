import os
import tempfile
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from faster_whisper import WhisperModel
import requests

from config import (
    WHISPER_MODEL_SIZE,
    WHISPER_DEVICE,
    WHISPER_COMPUTE_TYPE,
    OLLAMA_URL,
    OLLAMA_MODEL,
    SYSTEM_PROMPTS,
)
from parser import extraire_parametres_et_prompt

app = FastAPI(title="Voice AI Bridge Server", version="1.0.0")

_whisper_model = None


def get_whisper_model():
    global _whisper_model
    if _whisper_model is None:
        _whisper_model = WhisperModel(
            WHISPER_MODEL_SIZE,
            device=WHISPER_DEVICE,
            compute_type=WHISPER_COMPUTE_TYPE,
        )
    return _whisper_model


def transcrire_audio(chemin_fichier: str) -> str:
    model = get_whisper_model()
    segments, _ = model.transcribe(chemin_fichier, language="fr")
    texte = " ".join(seg.text for seg in segments).strip()
    return texte


def appeler_ollama(prompt: str, longueur: str) -> str:
    system_prompt = SYSTEM_PROMPTS.get(longueur, SYSTEM_PROMPTS["medium"])
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "system": system_prompt,
        "stream": False,
    }
    try:
        reponse = requests.post(OLLAMA_URL, json=payload, timeout=120)
        reponse.raise_for_status()
        data = reponse.json()
        return data.get("response", "").strip()
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=f"Erreur Ollama : {e}")


@app.post("/transcrire")
async def transcrire(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Aucun fichier reçu.")

    suffix = os.path.splitext(file.filename)[1] or ".webm"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        contenu = await file.read()
        tmp.write(contenu)
        tmp_path = tmp.name

    try:
        texte_brut = transcrire_audio(tmp_path)
        longueur, prompt = extraire_parametres_et_prompt(texte_brut)
        reponse_ia = appeler_ollama(prompt, longueur)

        return JSONResponse(
            content={
                "transcription_brute": texte_brut,
                "longueur": longueur,
                "prompt": prompt,
                "reponse_ia": reponse_ia,
            }
        )
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@app.get("/health")
def health():
    return {"status": "ok"}
