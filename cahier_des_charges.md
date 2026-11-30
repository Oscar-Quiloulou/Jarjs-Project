# CAHIER DES CHARGES : PROJET JARVIS V1

## 1. Page de garde / métadonnées
* **Titre du projet :** Prototype Assistant Vocal Connecté "Jarvis V1"
* **Version :** 1.0 (Brouillon)
* **Date :** [À compléter]
* **Auteur :** [À compléter]
* **Contributeurs :** [À compléter]
* **Statut :** En cours d'analyse / Validation des hypothèses
* **Source principale :** Schéma fonctionnel "Jarvis (2).pdf"

## 2. Contexte et objectif
Le projet vise à créer un assistant vocal physique de type "Push-to-Talk" nommé Jarvis V1. Le système repose sur une architecture distribuée en trois nœuds :
1. Un **client matériel** (ESP32-WROVER) équipé de boutons et d'un système audio.
2. Une **passerelle locale** (Raspberry Pi Zero 2 W) connectée en Bluetooth au client et équipée d'un module 4G.
3. Un **serveur distant** (Serveur Ubuntu) qui exécute les modèles d'IA (Speech-to-Text, traitement de la réponse, Text-to-Speech) via le protocole Wyoming.

L'objectif est de fournir un terminal autonome, connecté en 4G, capable de capter une requête vocale et de restituer une réponse audio générée par IA.

## 3. Périmètre
* **Inclus :** Sélection et intégration des composants (ESP32, RPi, HAT 4G, boutons, audio), architecture logicielle (Bluetooth, FastAPI, Wyoming), conception du boîtier, flux de données et d'énergie.
* **Exclu :** Développement ou fine-tuning des modèles d'IA, création d'un serveur cloud public (le système est orienté vers un serveur auto-hébergé), certification CE/FCC du boîtier final.

## 4. Analyse du schéma joint
Le document source décrit un flux de travail clair mais mélange les couches matérielles et logicielles.
* **Flux fonctionnel :** Appui bouton -> Enregistrement audio (ESP32) -> Transmission Bluetooth -> Réception RPi Zero 2W -> Requête API 4G -> Serveur Ubuntu -> Traitement STT/LLM/TTS -> Retour audio (4G) -> RPi -> Bluetooth -> ESP32 -> Lecture.
* **Composants identifiés :**
  * *Client :* ESP32-WROVER, Boutons poussoirs (Choix entre 12mm ou 16mm étanches).
  * *Passerelle :* Raspberry Pi Zero 2 W, Module SIM (Choix entre Waveshare SIM7080G ou SIM7600G-H).
  * *Serveur :* Serveur Ubuntu (aiserver).
  * *Software :* OHF-Voice / Wyoming, faster-whisper, FastAPI ("kokoro-FastAPI").
* **Ambiguïtés et points à clarifier :**
  * Le schéma mentionne des boutons 12V/24V/250V, ce qui correspond aux spécifications des interrupteurs, mais l'alimentation réelle de la logique ESP32/RPi reste à définir.
  * Le rôle exact du Bluetooth est identifié (liaison ESP32 <-> RPi) mais la gestion de l'appairage et de la reconnexion doit être spécifiée.

## 5. Exigences fonctionnelles

| ID | Fonction | Description | Priorité |
| :--- | :--- | :--- | :--- |
| F1 | Push-to-Talk | L'appui sur le bouton déclenche l'enregistrement. Le relâchement stoppe. | Haute |
| F2 | Transmission Bluetooth | Envoi du flux audio de l'ESP32 vers le Raspberry Pi. | Haute |
| F3 | Passerelle 4G | Le Raspberry Pi relaie la requête audio vers le serveur Ubuntu via le module 4G. | Haute |
| F4 | Traitement IA | Conversion Speech-to-Text, génération de réponse, Text-to-Speech sur le serveur. | Haute |
| F5 | Restitution | Retour du flux audio du serveur vers le RPi, puis vers l'ESP32 pour lecture. | Haute |
| F6 | Indication d'état | Feedback visuel ou sonore (LED, son) lors de l'enregistrement et du traitement. | Moyenne |

## 6. Exigences techniques

### 6.1 Matériel (BOM préliminaire)
* **Client (ESP32) :** ESP32-WROVER (nécessaire pour la PSRAM et le buffer audio).
* **Passerelle (RPi) :** Raspberry Pi Zero 2 W.
* **Connectivité 4G :** Waveshare SIM7600G-H (recommandé pour la 4G classique, adapté à l'audio) ou SIM7080G (NB-IoT/Cat-M, moins cher mais plus limité).
* **Interface Homme-Machine :** Bouton poussoir momentané étanche (Soit 12mm 2A, soit 16mm 3A en acier inoxydable).
* **Audio :** Microphone et Haut-parleur connectés à l'ESP32.
* **Boîtier :** À concevoir ("À FAIRE EN DERNIER" selon le schéma).

### 6.2 Logiciel et Services
* **OS Serveur :** Ubuntu.
* **OS Passerelle :** Raspberry Pi OS ou Ubuntu Server.
* **Protocole Serveur :** FastAPI (HTTP/REST) et protocole Wyoming pour l'intégration des services vocaux.
* **Pipeline IA :** `faster-whisper` (STT), LLM (traitement), `kokoro-FastAPI` (TTS).

### 6.3 Interfaces et Connectique
* **ESP32 :** GPIO pour les boutons, I2S pour le micro et l'ampli audio, Bluetooth pour la liaison RPi.
* **Raspberry Pi :** Bluetooth pour la liaison ESP32, UART/USB pour le HAT 4G.

> 📐 **ENCADRÉ SCHÉMA — Architecture générale du système**
> - **Fichier/image à insérer :** [à compléter]
> - **Légende :** [à compléter]
> - **Points à vérifier :** [à compléter]
> - **Espace réservé :**  
>   ```
>   [Insérer ici le schéma de construction]
>   ```

> 📐 **ENCADRÉ SCHÉMA — Implantation et construction du Raspberry Pi**
> - **Fichier/image à insérer :** [à compléter]
> - **Légende :** [à compléter]
> - **Points à vérifier :** [à compléter]
> - **Espace réservé :**  
>   ```
>   [Insérer ici le schéma de construction]
>   ```

## 7. Architecture système
Le système est divisé en trois nœuds :
1. **Nœud Client (ESP32) :** Gère l'acquisition audio via le bouton, la compression, et l'envoi Bluetooth.
2. **Nœud Passerelle (RPi Zero 2W) :** Reçoit l'audio en Bluetooth, gère la connexion 4G via le HAT, et fait les requêtes API vers le serveur.
3. **Nœud Serveur (Ubuntu) :** Reçoit la requête, exécute le pipeline Wyoming (Whisper + TTS), et renvoie l'audio.

> 📐 **ENCADRÉ SCHÉMA — Connexions GPIO / capteurs / actionneurs**
> - **Fichier/image à insérer :** [à compléter]
> - **Légende :** [à compléter]
> - **Points à vérifier :** [à compléter]
> - **Espace réservé :**  
>   ```
>   [Insérer ici le schéma de construction]
>   ```

## 8. Alimentation et sécurité électrique
* **Tensions requises :** 5V pour le Raspberry Pi, 3.3V pour l'ESP32, VBAT (3.4V-4.2V) pour le module SIM.
* **Courants de pointe :** Le module 4G peut tirer jusqu'à 2A en émission. L'alimentation du Raspberry Pi (et du HAT) doit être stable.
* **Protections :** Fusible réarmable (PolySwitch) sur l'entrée d'alimentation, découplage capacitif près du module SIM pour éviter les chutes de tension lors des pics 4G.

> 📐 **ENCADRÉ SCHÉMA — Câblage alimentation**
> - **Fichier/image à insérer :** [à compléter]
> - **Légende :** [à compléter]
> - **Points à vérifier :** [à compléter]
> - **Espace réservé :**  
>   ```
>   [Insérer ici le schéma de construction]
>   ```

## 9. Câblage et construction
* **Montage :** Le HAT SIM s'empile sur le Raspberry Pi Zero 2W. L'ESP32 est autonome et communique sans fil (Bluetooth). Les boutons sont câblés sur les GPIO de l'ESP32.
* **Précautions :** Éloigner l'antenne 4G du module audio pour éviter les interférences. Prévoir un débounce logiciel pour les boutons.

> 📐 **ENCADRÉ SCHÉMA — Boîtier et implantation mécanique**
> - **Fichier/image à insérer :** [à compléter]
> - **Légende :** [à compléter]
> - **Points à vérifier :** [à compléter]
> - **Espace réservé :**  
>   ```
>   [Insérer ici le schéma de construction]
>   ```

> 📐 **ENCADRÉ SCHÉMA — Connectique et passage de câbles**
> - **Fichier/image à insérer :** [à compléter]
> - **Légende :** [à compléter]
> - **Points à vérifier :** [à compléter]
> - **Espace réservé :**  
>   ```
>   [Insérer ici le schéma de construction]
>   ```

> 📐 **ENCADRÉ SCHÉMA — Vue éclatée ou plan de montage**
> - **Fichier/image à insérer :** [à compléter]
> - **Légende :** [à compléter]
> - **Points à vérifier :** [à compléter]
> - **Espace réservé :**  
>   ```
>   [Insérer ici le schéma de construction]
>   ```

## 10. Logiciel et configuration
1. **Serveur (Ubuntu) :** Installation des services Wyoming, `faster-whisper` et `kokoro-FastAPI`. Configuration des endpoints API.
2. **Passerelle (RPi) :** Configuration du Bluetooth (appairage avec l'ESP32), configuration du HAT 4G (APN), et écriture d'un script de pont (pont Bluetooth vers requête HTTP 4G).
3. **Client (ESP32) :** Flashage du firmware (ESP-IDF ou Arduino). Configuration du profil Bluetooth A2DP/HFP ou SPP pour le flux audio.

## 11. Tests et validation
* **Test unitaire 1 :** Appairage Bluetooth et transmission audio stable entre l'ESP32 et le RPi.
* **Test unitaire 2 :** Connexion 4G du RPi et envoi d'une requête API factice.
* **Test d'intégration :** Mesure de la latence totale (Appui -> Réponse audio). *Le RPi Zero 2W ne faisant que passerelle, la latence dépendra principalement de la connexion 4G et du serveur Ubuntu.*

> 📐 **ENCADRÉ SCHÉMA — Schéma de test / points de mesure**
> - **Fichier/image à insérer :** [à compléter]
> - **Légende :** [à compléter]
> - **Points à vérifier :** [à compléter]
> - **Espace réservé :**  
>   ```
>   [Insérer ici le schéma de construction]
>   ```

## 12. Maintenance et dépannage
* **Logs :** Centralisation des logs sur le serveur Ubuntu (FastAPI) et sur le RPi (erreurs AT du module SIM, statut Bluetooth).
* **Mise à jour :** OTA (Over-The-Air) pour l'ESP32. Mises à jour logicielles classiques pour le RPi et le serveur.

## 13. Risques et limites

| Risque | Impact | Mitigation |
| :--- | :--- | :--- |
| Coupure réseau 4G / Perte d'APN | Perte de fonctionnalité | File d'attente locale sur le RPi, reconnexion automatique. |
| Interférences audio (Bruit 4G) | Audio inutilisable | Blindage, séparation physique antenne/micro. |
| Déconnexion Bluetooth | Perte du client | Mécanisme de reconnexion automatique (watchdog). |

## 14. Budget et planning indicatifs

| Poste | Composant / Description | Prix Estimé (selon schéma) |
| :--- | :--- | :--- |
| Microcontrôleur | ESP32-WROVER | ~ 15€ |
| Connectivité | Waveshare SIM7080G (ou SIM7600G-H) | 40€ - 50€ (ou 90€ - 115€) |
| IHM | Boutons poussoirs (12mm ou 16mm) | ~ 17€ (complet) / 3€ - 7€ (essentiel) |
| Serveur | Raspberry Pi Zero 2W | 40€ - 50€ |
| Mécanique | Boîtier + Visserie | [À compléter] |
| **TOTAL** | **Option 1 (SIM7080G)** | **~ 100€** (hors boîtier) |
| **TOTAL** | **Option 2 (SIM7600G-H)** | **~ 165€** (hors boîtier) |

## 15. Livrables attendus
1. Code source commenté (Firmware ESP32, scripts RPi, Backend FastAPI/Wyoming).
2. Fichiers CAO du boîtier (STL/STEP).
3. Schémas électriques validés (Fritzing/KiCad).
4. Script d'installation automatique (Bash) pour le Raspberry Pi et le Serveur Ubuntu.

## 16. Annexes

### 16.1 Glossaire
* **Wyoming :** Protocole de communication pour les services de voix (STT/TTS).
* **HAT :** Hardware Attached on Top (carte d'extension pour Raspberry Pi).
* **NB-IoT / Cat-M :** Technologies cellulaires basse consommation (le SIM7080G). Moins adapté à l'audio en temps réel que la 4G LTE (SIM7600G).

### 16.2 Questions ouvertes / hypothèses (À compléter)
* **Hypothèse 1 :** Le schéma indique que l'ESP32 et le RPi communiquent en Bluetooth. L'ESP32 est-il alimenté par batterie ou sur secteur ? 
* **Hypothèse 2 :** L'audio est-il joué sur le client (ESP32 + DAC) ou sur le RPi ? Le schéma montre une flèche "Audio [answer]" qui revient vers l'ESP32, ce qui suggère une lecture sur le client.
* **Hypothèse 3 :** Le texte "kokoro-FastAPI" sur le schéma correspond-il bien au projet open-source Kokoro TTS ?

---
