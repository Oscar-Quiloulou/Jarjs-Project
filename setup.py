#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setup interactif - Voice AI Bridge
Détecte l'OS, les ressources et configure automatiquement
le serveur (PC Windows) ou le client (Raspberry Pi).
"""

import os
import sys
import platform
import subprocess
import shutil
import json

ROOT = os.path.dirname(os.path.abspath(__file__))
SERVER_DIR = os.path.join(ROOT, "server")
CLIENT_DIR = os.path.join(ROOT, "client_pi")


def print_header(titre):
    print("\n" + "=" * 60)
    print("  " + titre)
    print("=" * 60 + "\n")


def demander(question, options=None, defaut=None):
    if options:
        prompt = f"{question} ({'/'.join(options)})"
        if defaut:
            prompt += f" [{defaut}]"
        prompt += ": "
    else:
        prompt = f"{question}" + (f" [{defaut}]" if defaut else "") + ": "
    while True:
        reponse = input(prompt).strip()
        if not reponse and defaut is not None:
            return defaut
        if options and reponse not in options:
            print(f"  Choix invalide. Options : {', '.join(options)}")
            continue
        return reponse


def confirmer(question, defaut="non"):
    reponse = demander(question, options=["oui", "non"], defaut=defaut)
    return reponse == "oui"


def executer(commande, shell=False, check=True, capture=False):
    try:
        resultat = subprocess.run(
            commande,
            shell=shell,
            check=check,
            capture_output=capture,
            text=True,
        )
        return resultat
    except subprocess.CalledProcessError as e:
        print(f"  [Erreur] Commande echouee : {commande}")
        if capture and e.stdout:
            print(e.stdout)
        if capture and e.stderr:
            print(e.stderr)
        raise


def est_windows():
    return platform.system() == "Windows"


def est_linux():
    return platform.system() == "Linux"


def est_raspberry_pi():
    if not est_linux():
        return False
    try:
        with open("/proc/cpuinfo", "r") as f:
            cpuinfo = f.read()
        return "Raspberry Pi" in cpuinfo or "BCM" in cpuinfo
    except Exception:
        return False


def detecter_memoire():
    """Retourne la memoire RAM totale en Go."""
    if est_windows():
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", ctypes.c_ulong),
                    ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("sullExtendedVirtual", ctypes.c_ulonglong),
                ]
            mem = MEMORYSTATUSEX()
            mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
            return mem.ullTotalPhys / (1024 ** 3)
        except Exception:
            return None
    else:
        try:
            with open("/proc/meminfo", "r") as f:
                for ligne in f:
                    if ligne.startswith("MemTotal:"):
                        kb = int(ligne.split()[1])
                        return kb / (1024 ** 2)
        except Exception:
            return None
    return None


def detecter_cpu():
    try:
        return os.cpu_count() or 1
    except Exception:
        return 1


def detecter_os_et_ressources():
    print_header("Detection du systeme")
    systeme = platform.system()
    print(f"  OS detecte : {systeme} {platform.release()}")
    print(f"  Architecture : {platform.machine()}")

    ram = detecter_memoire()
    if ram is not None:
        print(f"  RAM totale : {ram:.1f} Go")
    else:
        print("  RAM totale : inconnue")

    cpu = detecter_cpu()
    print(f"  Coeurs CPU : {cpu}")

    is_pi = est_raspberry_pi()
    if is_pi:
        print("  Type : Raspberry Pi detecte")

    return {
        "os": systeme,
        "ram_go": ram,
        "cpu": cpu,
        "is_pi": is_pi,
        "is_windows": est_windows(),
        "is_linux": est_linux(),
    }


def verifier_commande(nom):
    return shutil.which(nom) is not None


def installer_tailscale_par_os(ressources):
    if ressources["is_windows"]:
        installer_tailscale_windows()
    elif ressources["is_linux"]:
        installer_tailscale_linux()
    else:
        print("  OS non supporte pour l'installation automatique de Tailscale.")
        print("  Installez Tailscale manuellement sur https://tailscale.com/download")
        if not confirmer("Tailscale est-il installe ?", defaut="non"):
            sys.exit(0)


def activer_tailscale():
    print_header("Connexion au reseau Tailscale")
    print("  Une page de navigateur va s'ouvrir pour l'authentification.")
    print("  Connectez-vous avec le meme compte sur les deux appareils.")
    executer(["tailscale", "up"])
    print("\n  Recuperation de l'ip Tailscale...")
    try:
        resultat = executer(["tailscale", "ip"], capture=True, check=False)
        ip = resultat.stdout.strip() if resultat.stdout else "inconnue"
        print(f"  IP Tailscale : {ip}")
    except Exception:
        print("  IP Tailscale : inconnue (tapez 'tailscale ip' pour la voir)")


def choisir_mode(ressources):
    print_header("Configuration - Choix du role")
    print("  1) SERVEUR  : PC avec Ollama + Whisper + API (port 8000)")
    print("  2) CLIENT   : Raspberry Pi avec micro + enregistrement + envoi audio")
    print("")
    choix = demander("Quel role pour ce poste ?", options=["1", "2", "serveur", "client"], defaut="1")
    if choix in ("2", "client"):
        return "client"
    return "serveur"


def verifier_python():
    print_header("Verification de Python")
    version = platform.python_version()
    print(f"  Python {version}")
    if verifier_commande("python") or verifier_commande("python3"):
        print("  Python est disponible.")
    else:
        print("  ERREUR : Python n'est pas trouve dans le PATH.")
        sys.exit(1)


def creer_venv(dossier):
    venv = os.path.join(dossier, "venv")
    if os.path.exists(venv):
        print(f"  Environnement virtuel deja present : {venv}")
        return venv
    print(f"  Creation de l'environnement virtuel dans {dossier}...")
    executer([sys.executable, "-m", "venv", venv])
    return venv


def chemin_python_venv(venv):
    if est_windows():
        return os.path.join(venv, "Scripts", "python.exe")
    return os.path.join(venv, "bin", "python")


def chemin_pip_venv(venv):
    if est_windows():
        return os.path.join(venv, "Scripts", "pip.exe")
    return os.path.join(venv, "bin", "pip")


def installer_dependances(dossier, venv, requirements):
    print_header(f"Installation des dependances - {dossier}")
    pip = chemin_pip_venv(venv)
    if not os.path.exists(requirements):
        print(f"  Fichier requirements introuvable : {requirements}")
        return
    executer([pip, "install", "--upgrade", "pip"])
    executer([pip, "install", "-r", requirements])
    print("  Dependances installees.")


def configurer_serveur(ressources):
    print_header("Configuration - Serveur")
    ram = ressources["ram_go"] or 8
    cpu = ressources["cpu"] or 4

    print(f"  Ressources detectees : {ram:.1f} Go RAM, {cpu} coeur(s) CPU")

    if ram >= 8:
        modele = "llama3.2:3b"
        whisper_size = "base"
        whisper_compute = "int8"
    elif ram >= 4:
        modele = "llama3.2:1b"
        whisper_size = "small"
        whisper_compute = "int8"
    else:
        modele = "llama3.2:1b"
        whisper_size = "tiny"
        whisper_compute = "int8"

    print(f"  Modele Ollama recommande : {modele}")
    print(f"  Taille Whisper recommandee : {whisper_size}")

    config_path = os.path.join(SERVER_DIR, "config.py")
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            contenu = f.read()
    else:
        contenu = ""

    contenu = contenu.replace(
        'WHISPER_MODEL_SIZE = "base"', f'WHISPER_MODEL_SIZE = "{whisper_size}"'
    )
    contenu = contenu.replace(
        'WHISPER_COMPUTE_TYPE = "int8"', f'WHISPER_COMPUTE_TYPE = "{whisper_compute}"'
    )
    contenu = contenu.replace(
        'OLLAMA_MODEL = "llama3.2:3b"', f'OLLAMA_MODEL = "{modele}"'
    )

    with open(config_path, "w", encoding="utf-8") as f:
        f.write(contenu)
    print(f"  Fichier {config_path} mis a jour.")

    installer_tailscale_par_os(ressources)
    activer_tailscale()

    print_header("Lancement du serveur")
    print("  Le serveur doit etre lance avec :")
    print("    uvicorn server:app --host 0.0.0.0 --port 8000")
    print("  L'option --host 0.0.0.0 est indispensable pour Tailscale.")


def configurer_client(ressources):
    print_header("Configuration - Client")

    if ressources["is_linux"]:
        print("  Installation des paquets systeme requis...")
        executer("sudo apt-get update && sudo apt-get install -y python3-pyaudio flac wget unzip", shell=True)
    else:
        print("  Installez manuellement : pyaudio, flac, wget, unzip selon votre OS.")

    installer_tailscale_par_os(ressources)
    activer_tailscale()

    ip_serveur = demander("IP Tailscale de votre PC serveur (ex: 100.x.y.z)")
    config_path = os.path.join(CLIENT_DIR, "config.py")
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            contenu = f.read()
    else:
        contenu = ""

    import re
    contenu = re.sub(
        r'SERVER_URL = "http://[^"]+:8000/transcrire"',
        f'SERVER_URL = "http://{ip_serveur}:8000/transcrire"',
        contenu,
    )

    with open(config_path, "w", encoding="utf-8") as f:
        f.write(contenu)
    print(f"  Fichier {config_path} mis a jour avec l'ip serveur : {ip_serveur}")

    print_header("Telechargement du modele Vosk")
    modele_zip = "https://alphacephei.com/vosk/models/vosk-model-small-fr-0.22.zip"
    if not os.path.exists(os.path.join(CLIENT_DIR, "model_vosk")):
        print("  Telechargement du modele Vosk (40 Mo) ...")
        executer(f"wget {modele_zip} -O vosk-model.zip", cwd=CLIENT_DIR, shell=True)
        executer("unzip vosk-model.zip", cwd=CLIENT_DIR, shell=True)
        executer("mv vosk-model-small-fr-0.22 model_vosk", cwd=CLIENT_DIR, shell=True)
        executer("rm vosk-model.zip", cwd=CLIENT_DIR, shell=True)
        print("  Modele Vosk installe.")
    else:
        print("  Le modele Vosk est deja present.")

    venv = creer_venv(CLIENT_DIR)
    installer_dependances(CLIENT_DIR, venv, os.path.join(CLIENT_DIR, "requirements.txt"))

    print_header("Configuration terminee - Client")
    print("  Pour lancer le client :")
    print("    cd client_pi")
    print("    python3 client.py")


def main():
    print_header("Setup interactif - Voice AI Bridge")
    print("  Ce script configure automatiquement ce poste")
    print("  en fonction de l'OS et des ressources detectees.\n")

    verifier_python()
    ressources = detecter_os_et_ressources()

    print("\n  Resume de la detection :")
    print(f"    OS : {ressources['os']}")
    print(f"    RAM : {ressources['ram_go']:.1f} Go" if ressources["ram_go"] else "    RAM : inconnue")
    print(f"    CPU : {ressources['cpu']} coeur(s)")
    print(f"    Raspberry Pi : {'Oui' if ressources['is_pi'] else 'Non'}")

    if not confirmer("\nVoulez-vous continuer avec la configuration ?", defaut="oui"):
        print("  Configuration annulee.")
        sys.exit(0)

    role = choisir_mode(ressources)

    print("\n" + "-" * 60)
    if role == "serveur":
        configurer_serveur(ressources)
    else:
        configurer_client(ressources)

    print("\n" + "=" * 60)
    print("  SETUP TERMINE AVEC SUCCES")
    print("=" * 60 + "\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n  Installation interromcue par l'utilisateur.")
        sys.exit(1)
    except Exception as e:
        print(f"\n  ERREUR : {e}")
        sys.exit(1)
