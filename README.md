# Voice AI Bridge (Raspberry Pi 4G ➔ PC Ollama)

Système de commande vocale déporté permettant d'enregistrer une requête vocale sur un **Raspberry Pi Zero 2 W** (connecté en 4G), de l'envoyer à un **PC serveur** (8 Go RAM) pour la transcrire via **Faster-Whisper**, d'extraire des paramètres vocaux, et d'obtenir une réponse via **Ollama**.

## Commandes vocales supportées

Formulez votre phrase sur ce modèle :
> **"[Paramètre] start [Votre demande] stop"**

* **Paramètres (avant `start`)** :
  * `short` (ou `court`) : Réponse très brève (1-2 phrases).
  * `medium` (ou `moyen`) : Réponse équilibrée (par défaut si non précisé).
  * `long` : Réponse détaillée et structurée.
* **`start`** : Indique la fin des paramètres et le début de la requête.
* **`stop`** : Détecté en temps réel par le Raspberry Pi pour couper le micro et envoyer l'audio.

**Exemple :** *"Short start donne-moi la capitale de l'Australie stop"*

---

## Prérequis Réseau (Indispensable pour la 4G)

Le Raspberry Pi étant sur un réseau mobile (4G), installez **[Tailscale](https://tailscale.com)** (gratuit) sur le PC et sur le Raspberry Pi pour créer un tunnel privé sécurisé sans ouvrir les ports de votre box internet. Notez l'IP Tailscale de votre PC (ex: `100.x.y.z`).

---

## Installation : Côté Serveur (PC 8 Go RAM)

1. Installez [Ollama](https://ollama.com) et téléchargez un modèle léger adapté aux 8 Go de RAM :
   ```bash
   ollama pull llama3.2:3b
   ```
2. Installez les dépendances Python :
   ```bash
   cd server_pc
   python -m venv venv
   source venv/bin/activate  # Sur Windows : venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Lancez le serveur :
   ```bash
   uvicorn server:app --host 0.0.0.0 --port 8000
   ```

---

## Installation : Côté Client (Raspberry Pi Zero 2 W)

1. Installez les paquets système requis :
   ```bash
   sudo apt-get update && sudo apt-get install -y python3-pyaudio flac wget unzip
   ```
2. Téléchargez le modèle léger Vosk (40 Mo) pour la détection du mot "stop" :
   ```bash
   cd client_pi
   wget https://alphacephei.com
   unzip vosk-model-small-fr-0.22.zip
   mv vosk-model-small-fr-0.22 model_vosk
   rm vosk-model-small-fr-0.22.zip
   ```
3. Installez les dépendances Python :
   ```bash
   pip install -r requirements.txt
   ```
4. Configurez l'IP Tailscale de votre PC dans `client_pi/config.py`, puis lancez le client :
   ```bash
   python3 client.py
   ```
