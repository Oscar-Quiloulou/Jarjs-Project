
import pyaudio
import wave
import json
import subprocess
import time
import requests
import os
from vosk import Model, KaldiRecognizer

import config

RECORD_TIMEOUT_SECONDS = 30

def initialiser_vosk():
    if not os.path.exists(config.VOSK_MODEL_PATH):
        raise FileNotFoundError(f"Le dossier '{config.VOSK_MODEL_PATH}' est introuvable. Suivez le README.")
    
    print("Chargement du détecteur de mot-clé Vosk...")
    model = Model(config.VOSK_MODEL_PATH)
    # Grammaire restreinte uniquement au mot "stop" pour une détection rapide et fiable
    return KaldiRecognizer(model, config.SAMPLE_RATE, '["stop", "[unk]"]')

def enregistrer_jusqua_stop(audio_interface: pyaudio.PyAudio, recognizer: KaldiRecognizer):
    stream = audio_interface.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=config.SAMPLE_RATE,
        input=True,
        frames_per_buffer=config.CHUNK_SIZE
    )
    
    frames = []
    debut = time.time()
    print("\n--- ÉCOUTE EN COURS (Dites 'stop' à la fin de votre phrase) ---")

    while True:
        if time.time() - debut > config.RECORD_TIMEOUT_SECONDS:
            print(">> Timeout d'enregistrement atteint. Envoi de l'audio.")
            break

        data = stream.read(config.CHUNK_SIZE, exception_on_overflow=False)
        frames.append(data)
        
        if recognizer.AcceptWaveform(data):
            resultat = json.loads(recognizer.Result())
            if "stop" in resultat.get("text", ""):
                print(">> Mot-clé 'stop' détecté ! Fin de l'enregistrement.")
                break

    stream.stop_stream()
    stream.close()

    # Sauvegarde en WAV temporaire
    with wave.open(config.TEMP_WAV, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(audio_interface.get_sample_size(pyaudio.paInt16))
        wf.setframerate(config.SAMPLE_RATE)
        wf.writeframes(b"".join(frames))

    # Compression en FLAC pour réduire la taille de 80% avant l'envoi 4G
    subprocess.run(
        ["flac", "-f", "-s", config.TEMP_WAV, "-o", config.TEMP_FLAC],
        check=True
    )

def envoyer_au_serveur():
    print("Envoi de l'audio compressé vers le serveur via 4G...")
    try:
        with open(config.TEMP_FLAC, "rb") as f:
            reponse = requests.post(config.SERVER_URL, files={"file": f}, timeout=60)
            reponse.raise_for_status()
            data = reponse.json()
            
            print("\n================ RÉSULTAT ================")
            print(f"Transcription : {data.get('transcription_brute')}")
            print(f"Mode détecté  : {data.get('longueur').upper()}")
            print(f"Prompt envoyé : {data.get('prompt')}")
            print(f"\nRéponse IA :\n{data.get('reponse_ia')}")
            print("==========================================\n")
            
    except requests.RequestException as e:
        print(f"[Erreur réseau] Impossible de joindre le serveur : {e}")
    finally:
        # Nettoyage des fichiers locaux
        for fichier in [config.TEMP_WAV, config.TEMP_FLAC]:
            if os.path.exists(fichier):
                os.remove(fichier)

if __name__ == "__main__":
    recognizer = initialiser_vosk()
    p = pyaudio.PyAudio()
    
    try:
        while True:
            enregistrer_jusqua_stop(p, recognizer)
            envoyer_au_serveur()
    except KeyboardInterrupt:
        print("\nArrêt du programme.")
    finally:
        p.terminate()
