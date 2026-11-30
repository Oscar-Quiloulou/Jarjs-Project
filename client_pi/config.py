
# Remplacez par l'adresse IP Tailscale de votre PC serveur
SERVER_URL = "http://100.x.y.z:8000/transcrire"

# Paramètres audio (16kHz mono = optimal pour Whisper et léger pour la 4G)
SAMPLE_RATE = 16000
CHUNK_SIZE = 4000
VOSK_MODEL_PATH = "model_vosk"

# Fichiers temporaires
TEMP_WAV = "temp_record.wav"
TEMP_FLAC = "temp_record.flac"

# Timeout max d'enregistrement en secondes (securite si "stop" n'est pas dit)
RECORD_TIMEOUT_SECONDS = 30
