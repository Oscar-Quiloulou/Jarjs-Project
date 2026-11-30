
# Configuration du modèle Whisper (optimisé pour 8 Go RAM)
WHISPER_MODEL_SIZE = "base"
WHISPER_DEVICE = "cpu"
WHISPER_COMPUTE_TYPE = "int8"

# Configuration d'Ollama
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2:3b"

# Consignes système selon le paramètre détecté
SYSTEM_PROMPTS = {
    "short": "Réponds en français de manière très courte et directe (1 à 2 phrases maximum).",
    "medium": "Réponds en français de manière claire et équilibrée (un court paragraphe).",
    "long": "Réponds en français de manière détaillée, complète et structurée."
}
