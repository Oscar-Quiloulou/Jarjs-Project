
import re

def extraire_parametres_et_prompt(texte_brut: str) -> tuple[str, str]:
    """
    Sépare les paramètres situés avant 'start' et isole la requête entre 'start' et 'stop'.
    """
    texte_min = texte_brut.lower().strip()

    # Découpage autour du mot-clé 'start'
    if re.search(r'\bstart\b', texte_min):
        parties = re.split(r'\bstart\b', texte_min, maxsplit=1)
        zone_params = parties[0]
        reste = parties[1] if len(parties) > 1 else ""
    else:
        zone_params = ""
        reste = texte_min

    # Suppression du mot-clé 'stop' et de ce qui suit
    parties_stop = re.split(r'\bstop\b', reste, maxsplit=1)
    prompt_final = parties_stop[0]
    # Nettoyage des ponctuations résiduelles en début/fin
    prompt_final = prompt_final.strip(".,!? ")

    # Détection du paramètre de longueur (medium par défaut)
    longueur = "medium"
    if re.search(r'\b(short|court)\b', zone_params):
        longueur = "short"
    elif re.search(r'\b(long)\b', zone_params):
        longueur = "long"
    elif re.search(r'\b(medium|moyen)\b', zone_params):
        longueur = "medium"

    return longueur, prompt_final
