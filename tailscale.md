# Configuration Tailscale

Ce document explique comment installer et configurer Tailscale sur le **PC serveur** et le **Raspberry Pi** afin de créer un tunnel privé sécurisé entre les deux, sans ouvrir les ports de la box internet.

Le Raspberry Pi étant connecté en 4G, Tailscale permet au client d'atteindre le serveur via son IP Tailscale (`100.x.y.z`).

---

## 1. Côté Serveur (PC 8 Go RAM - Windows)

### Installation

1. Téléchargez et installez Tailscale depuis https://tailscale.com/download
2. Ouvrez un terminal (PowerShell ou Invite de commandes) et connectez-vous :

```powershell
tailscale up
```

3. Un lien s'affiche. Ouvrez-le dans votre navigateur, connectez-vous avec votre compte Google/Microsoft/Apple, puis autorisez l'appareil.

### Récupérer l'IP Tailscale du serveur

```powershell
tailscale ip
```

Notez l'adresse affichée (ex: `100.x.y.z`). C'est cette IP que vous devez renseigner dans `client_pi/config.py` :

```python
SERVER_URL = "http://100.x.y.z:8000/transcrire"
```

### Vérification du serveur

Assurez-vous que le serveur écoute sur toutes les interfaces (Tailscale incluse) :

```powershell
uvicorn server:app --host 0.0.0.0 --port 8000
```

L'option `--host 0.0.0.0` est indispensable pour que Tailscale puisse acheminer le trafic vers le port 8000.

### Tester la connectivité depuis le Raspberry Pi

```bash
ping 100.x.y.z
```

---

## 2. Côté Raspberry Pi (Raspberry Pi Zero 2 W - Raspberry Pi OS)

### Installation

1. Mettez à jour le système :

```bash
sudo apt-get update && sudo apt-get upgrade -y
```

2. Installez Tailscale :

```bash
curl -fsSL https://tailscale.com/install.sh | sh
```

3. Connectez l'appareil à votre réseau Tailscale :

```bash
sudo tailscale up
```

4. Un lien s'affiche. Ouvrez-le depuis un navigateur (sur le Pi ou un autre appareil), connectez-vous avec le **même compte Tailscale** que le serveur, puis autorisez l'appareil.

### Récupérer l'IP Tailscale du Raspberry Pi

```bash
tailscale ip
```

### Configurer le client vocal

Éditez `client_pi/config.py` et remplacez l'IP par celle de votre serveur PC :

```python
SERVER_URL = "http://100.x.y.z:8000/transcrire"
```

### Activer l'authentification sans mot de passe (optionnel, recommandé sur le Pi)

Pour éviter de devoir saisir `sudo` à chaque lancement de `tailscale up` :

```bash
sudo tailscale set --accept-routes=true
```

### Tester la connectivité vers le serveur

```bash
ping 100.x.y.z
curl -v http://100.x.y.z:8000/docs
```

---

## Vérification globale

Depuis le Raspberry Pi, vous devriez pouvoir joindre le serveur via son IP Tailscale. Une fois les deux appareils connectés au même réseau Tailscale (même compte), le client peut envoyer l'audio au serveur en 4G sans ouvrir aucun port sur la box internet.

### Dépannage

| Problème | Solution |
|----------|----------|
| `tailscale up` ne s'affiche pas | Vérifiez que vous êtes connecté à internet |
| IP inaccessible | Vérifiez que les deux appareils sont sur le même compte Tailscale |
| Connexion refusée sur le port 8000 | Vérifiez que le serveur est lancé avec `--host 0.0.0.0` |
| Perte de connexion 4G | Vérifiez la couverture réseau du Raspberry Pi |
