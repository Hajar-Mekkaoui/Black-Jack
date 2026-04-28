
# ---------------------------
# Importations : 
# ---------------------------

import random
import json
import time
from colorama import Fore , Style
import re 


# ---------------------------
# Sous-Programmes : 
# ---------------------------




def creer_sabot():
    couleurs = ['♥', '♦', '♣', '♠']  #les quatre couleurs classiques des cartes
    valeurs = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']   #toutes les valeurs possibles d’une carte
    sabot = []   # on a crée un sabot vide qui va contenir toutes les cartes
     # on répète 6 fois pour simuler 6 jeux de cartes
    for _ in range(6): 
        for v in valeurs:
            for c in couleurs:
                sabot.append((v, c)) # ajoute dans la liste vide : tuple (v,c)
    random.shuffle(sabot) # on mélange toutes les cartes pour que l’ordre soit aléatoire.
    return sabot


def tirer_carte(sabot):
    if len(sabot) == 0: # on verifie si le sabot est vide 
        sabot = creer_sabot()  #Si oui  il recrée un sabot on appelant la fonction  creer_sabot()
    carte = sabot.pop()  # retire la dernière carte du sabot et la renvoie
    return carte, sabot # retourne à la fois la carte tirée et le sabot mis à jour



# Fonction Calcule la valeur Totale d une main : 

def valeur_main(main):  #calcule la valeur totale d’une main
    total = 0  #stocke la somme des cartes
    nb_as = 0  #Compteur du nombre d’As dans la main
    for valeur, _ in main:
        if valeur in ['J', 'Q', 'K']: # J, Q, K == valent 10
            total += 10
        elif valeur == 'A':
            total += 1
            nb_as += 1
        else:
            total += int(valeur)
        #si on a AS et que total des cartes +10 est inferieur a 21
    while nb_as > 0 and total + 10 <= 21:
        total += 10 # donc le AS se compte un 11 EN AJOUTANT UN 10
        nb_as -= 1 # decrementer le nombre de AS 
    return total




# Supprime les codes de couleur ANSI pour calculer la vraie largeur


# Pour calculer la largeur "réelle" du texte sans couleur.
def strip_ansi(text):
    ansi_escape = re.compile(r'\x1b\[[0-9;]*m')
    return ansi_escape.sub('', text)



# Coloration des cartes

#Pour  transformer une liste de cartes  en texte coloré
def colorer_cartes(main):
    """Retourne la main avec symboles colorés (♥♦ rouges, ♣♠ blancs)."""
    if not main:
        return "(aucune)"  # si la main est vide

    cartes_colorées = []
    for valeur, symbole in main:
        # on choisit une couleur selon le symbole
        if symbole in ['♥', '♦']:
            couleur = Fore.RED
        elif symbole in ['♣', '♠']:
            couleur = Fore.WHITE
        else:
            couleur = Fore.RESET  # couleur neutre par défaut

        # on assemble la valeur + symbole coloré
        cartes_colorées.append(f"{valeur}{couleur}{symbole}{Style.RESET_ALL}")

    # on renvoie toutes les cartes séparées par un espace
    return " ".join(cartes_colorées)



# Afficher une main simple (pour les messages texte)

# Cette fonction affiche les cartes d'un joueur ou de la banque sous forme de texte classique, pas sous forme de tableau.

# Si cacher=True et que la main contient plusieurs cartes,
# seule la première sera affichée, la seconde sera masquée ([??]).
def afficher_main(nom, main, cacher=False):
    """Affiche une main simple, avec ou sans carte cachée."""
    if cacher and len(main) >= 2:
        # Si on doit cacher une carte (cas de la banque au début)
        premiere = colorer_cartes([main[0]])  # on colorie la première
        print(f"{nom} : {premiere} [??]")     # on masque la deuxième
    else:
        # sinon on affiche toute la main et le total
        cartes = colorer_cartes(main) if main else "(aucune)"
        total = valeur_main(main) if main else 0
        print(f"{nom} : {cartes} (total: {total})")



# Afficher la table alignée (vue globale du jeu)

# Cette fonction affiche toute la table de jeu :
# - la banque (avec carte cachée si cacher_banque=True)
# - les 5 cadres (joueurs réels ou emplacements vides)
# L'affichage est toujours centré et aligné grâce à strip_ansi().
def afficher_table(main_banque, noms, mains, cacher_banque=False):
    nb_max = 5              # nombre maximal de cadres visibles
    largeur_cadre = 22      # largeur fixe pour chaque cadre
    espace = 4              # espace horizontal entre les cadres
    total_largeur = nb_max * largeur_cadre + (nb_max - 1) * espace

    # --- Entête du tableau ---
    print(Fore.GREEN + "\n" + "=" * total_largeur)
    print("TABLE DE BLACKJACK".center(total_largeur))
    print("=" * total_largeur + Style.RESET_ALL)

    # --- Affichage de la banque ---
    print(Fore.MAGENTA + "\n" + "---- BANQUE ----".center(total_largeur) + Style.RESET_ALL)

    # Si la banque doit cacher une carte (début du jeu)
    if cacher_banque and len(main_banque) >= 2:
        premiere = colorer_cartes([main_banque[0]])   # carte visible
        cartes_banque = f"{premiere} [??]"            # + carte masquée
        total_banque = None                           # on ne montre pas le total
    else:
        cartes_banque = colorer_cartes(main_banque) if main_banque else "(aucune)"
        total_banque = valeur_main(main_banque) if main_banque else 0

    # Ligne d'affichage de la banque
    if total_banque is None:
        texte_banque = f"Banque : {cartes_banque}"
    else:
        texte_banque = f"Banque : {cartes_banque}  (total: {total_banque})"

    print(texte_banque.center(total_largeur))
    print(Fore.GREEN + "=" * total_largeur + Style.RESET_ALL)

    # --- Création des cadres pour les joueurs ---
    cadres = []
    for i in range(nb_max):
        if i < len(noms):
            # pour les joueurs existants
            nom = noms[i]
            main = mains[i] if i < len(mains) else []
            cartes = colorer_cartes(main) if main else "(aucune)"
            total = valeur_main(main) if main else 0
            titre = f"{nom} ({total})"
            contenu = cartes
        else:
            # pour les emplacements vides
            titre = "Emplacement libre"
            contenu = "------"

        # on calcule les marges internes en ignorant les codes couleur
        titre_brut = strip_ansi(titre)
        contenu_brut = strip_ansi(contenu)
        pad_titre = (largeur_cadre - 2 - len(titre_brut)) // 2
        pad_contenu = (largeur_cadre - 2 - len(contenu_brut)) // 2

        # on construit chaque cadre ligne par ligne
        cadre = [
            "+" + "-" * (largeur_cadre - 2) + "+",  # bord supérieur
            "|" + " " * pad_titre + titre + " " * (largeur_cadre - 2 - pad_titre - len(titre_brut)) + "|",
            "|" + " " * pad_contenu + contenu + " " * (largeur_cadre - 2 - pad_contenu - len(contenu_brut)) + "|",
            "+" + "-" * (largeur_cadre - 2) + "+",  # bord inférieur
        ]
        cadres.append(cadre)

    # --- Affichage final des 5 cadres côte à côte ---
    print()
    for ligne in range(4):  # chaque cadre contient 4 lignes
        print((" " * espace).join(c[ligne] for c in cadres))

    print(Fore.GREEN + "=" * total_largeur + Style.RESET_ALL)

# Conseil pour joueurs humain 
# donne un conseil au joueur selon :

# - sa main (main_joueur)
# - la carte visible de la banque (carte_banque)

def conseiller_action(main_joueur, carte_banque):

    # On calcule le total des cartes du joueur
    total_j = valeur_main(main_joueur)
    # On récupère juste la valeur de la carte de la banque 
    valeur_banque = carte_banque[0]

    # On convertit la valeur de la banque en un nombre (utile pour comparer après)

    if valeur_banque in ['J', 'Q', 'K']:    # les figures valent 10
        v_b = 10
    elif valeur_banque == 'A':             # l'as vaut 11 quand c'est utile
        v_b = 11
    else:
        v_b = int(valeur_banque)           # sinon c'est un nombre normal 


    #  Début des règles de stratégie 

    # Si le total du joueur est très faible
    if total_j <= 11:
        return "tirer", "Votre total est faible, vous ne risquez pas de dépasser 21."

    # Si le total du joueur est entre 12 et 16
    elif 12 <= total_j <= 16:
        # Si la banque a une carte forte (7 ou plus)
        if v_b >= 7:
            return ("tirer",
                    f"La banque montre une carte forte ({valeur_banque}), "
                    "mieux vaut essayer d'améliorer votre main.")
        else:
            # La banque a une carte faible (2 à 6)
            return ("rester",
                    f"La banque montre une carte faible ({valeur_banque}), "
                    "vous pouvez attendre qu'elle dépasse 21.")

    # Si le joueur a 17 ou plus
    elif total_j >= 17:
        return "rester", "Votre total est élevé, le risque de dépasser 21 est trop grand."

    # Si le total vaut 10 ou 11 : très bon moment pour doubler

    elif total_j == 10 or total_j == 11:
        return "doubler", "C'est une bonne main pour doubler votre mise et tirer une seule carte."

    # Cas par défaut 
    else:
        return "rester", "Situation stable, restez pour limiter les risques."


# ---------------------------
# Stratégies pour robots
# ---------------------------
#D'apres le tableau  de Black Jack 

   

def strategie_robot_faible(main, carte_banque, argent, mise_actuelle):

    """
    Robot débutant : applique quelques règles de base du Blackjack
    mais de façon simplifiée et parfois aléatoire.

    """


    total = valeur_main(main)
    valeur_banque = carte_banque[0]

    # Conversion de la carte banque en valeur numérique
    if valeur_banque in ['J', 'Q', 'K']:
        v_b = 10
    elif valeur_banque == 'A':
        v_b = 11
    else:
        v_b = int(valeur_banque)


    # Décision simpliste
    if total <= 11:
        return "tirer"
    elif 12 <= total <= 16:
        # Tire si la banque est forte (7 ou plus)
        return "tirer" if v_b >= 7 else "rester"
    elif total >= 17:
        return "rester"

    # Petite part de hasard pour simuler l'hésitation d'un joueur novice
    #le robot choisie au hasard soit Tirer ou Rester

    return random.choice(["tirer", "rester"])  



# Fonction qui décide ce que fait un robot de niveau "moyen".
# Ce robot joue à peu près comme un vrai joueur qui connaît les bases.

def strategie_robot_moyen(main, carte_banque, argent, mise_actuelle):

    """
    Robot intermédiaire : suit les grandes lignes de la stratégie de base.
    Prend en compte la carte visible de la banque.
    """
    # On calcule le total de la main du robot
    total = valeur_main(main)

    # On récupère seulement la valeur de la carte visible de la banque
    valeur_banque = carte_banque[0]

    # On transforme cette valeur en un nombre pour pouvoir comparer
    if valeur_banque in ['J', 'Q', 'K']:   # les figures valent 10
        v_b = 10
    elif valeur_banque == 'A':             # l'as vaut 11 dans le doute
        v_b = 11
    else:
        v_b = int(valeur_banque)           # sinon on convertit en entier (ex : '7' → 7)

    # =============================
    #  Stratégie du robot moyen
    # =============================

    # 1) Si son total est très faible, il tire sans hésiter
    if total <= 11:
        return "tirer"

    # 2) Si son total est entre 12 et 16
    elif 12 <= total <= 16:

        # Si la banque a une carte forte (7 à As), il vaut mieux tirer
        if v_b >= 7:
            return "tirer"

        # Sinon la banque a une carte faible (2 à 6), il reste
        else:
            return "rester"

    # 3) Si son total est 10 ou 11, c'est souvent un bon moment pour doubler
    elif total in [10, 11] and argent >= mise_actuelle:

        # On double seulement si la banque est faible (2 à 6)
        if v_b <= 6:
            return "doubler"
        else:
            # Si la banque est forte, il vaut mieux tirer
            return "tirer"

    # 4) Si son total est 17 ou plus : il reste
    elif total >= 17:
        return "rester"

    # Cas par défaut (si jamais aucune condition ne rentre) → rester
    return "rester"

"""
    Robot expert : suit la stratégie de base du Blackjack.
    Analyse la carte de la banque, la main du joueur et agit
    de façon quasi optimale.
    """

# Stratégie du robot "fort"
# Ce robot joue presque comme un vrai joueur pro de blackjack.

def strategie_robot_fort(main, carte_banque, argent, mise_actuelle):

    # On calcule le total des cartes du robot
    total = valeur_main(main)

    # On récupère seulement la valeur de la carte visible de la banque
    valeur_banque = carte_banque[0]

    # On convertit cette valeur en nombre pour pouvoir comparer
    if valeur_banque in ['J', 'Q', 'K']:  # les figures valent 10
        v_b = 10
    elif valeur_banque == 'A':            # l'as vaut 11 dans la stratégie
        v_b = 11
    else:
        v_b = int(valeur_banque)          # sinon on convertit en entier (ex : '6' → 6)

    #  GESTION DES MAINS AVEC AS
   

    # On récupère juste la valeur de chaque carte (pour voir si on a un As)
    valeurs_cartes = []
    for carte in main:
       valeurs_cartes.append(carte[0])

    has_ace = 'A' in valeurs_cartes    # True si le robot possède un As

   
    # 1) GESTION DU DOUBLE
 

    # On ne peut doubler que si on a exactement 2 cartes ET l'argent nécessaire
    if len(main) == 2 and argent >= mise_actuelle:

        # Double sur 11 toujours
        # Double sur 10 si la banque n'a pas une carte très forte
        if total == 11 or (total == 10 and v_b < 10):
            return "doubler"

   
    # 2) GESTION DU SPLIT
   

    # On peut splitter seulement avec une paire (deux cartes identiques)
    if len(main) == 2 and main[0][0] == main[1][0]:

        # Les joueurs pro ne split qu'avec As ou 8 (règle classique du blackjack)
        if main[0][0] in ['A', '8']:
            return "split"

   
    # 3) MAINS "SOFT" AVEC AS
    #    (un As peut compter 11)
    

    if has_ace and total <= 21:

        # Un soft <= 17 → on tire
        if total <= 17:
            return "tirer"

        # Un soft 18-21 : dépend de la carte de la banque
        elif 18 <= total <= 21:
            if v_b >= 9:
                # Banque forte → on tire pour essayer d'améliorer
                return "tirer"
            else:
                # Banque faible → on reste
                return "rester"

    
    # 4) MAINS "DURES" (pas d'As)
   

    if total <= 11:
        return "tirer"

    elif 12 <= total <= 16:
        # Banque forte → tirer
        if v_b >= 7:
            return "tirer"
        # Banque faible → rester
        else:
            return "rester"

    else:
        # Total >= 17 → toujours rester
        return "rester"

# ---------------------------
# Sauvegarde / chargement
# ---------------------------

def sauvegarder_partie_complete(
    argents, sabot, noms, niveaux_robots, mains, main_banque, 
    mises, splits, assurances, mises_deduites=True, tour_termine=False
):

    # MAINS sérialisables
    mains_serialisable = {}
    for i in range(len(noms)):
        nom = noms[i]
        mains_serialisable[nom] = []
        for c in mains[i]:
            mains_serialisable[nom].append(list(c))

    # SPLITS sérialisables
    splits_serialisable = {}
    for i in range(len(noms)):
        nom = noms[i]
        if splits[i]:
            nouvelle_split = []
            for c in splits[i]:
                nouvelle_split.append(list(c))
            splits_serialisable[nom] = nouvelle_split
        else:
            splits_serialisable[nom] = None

    # MAIN DE LA BANQUE sérialisable
    main_banque_serialisable = []
    for c in main_banque:
        main_banque_serialisable.append(list(c))

    # ARGENTS sérialisables
    argents_serialisable = {}
    for i in range(len(noms)):
        argents_serialisable[noms[i]] = argents[i]

    # MISES sérialisables
    mises_serialisable = {}
    for i in range(len(noms)):
        mises_serialisable[noms[i]] = mises[i]

    # ASSURANCES sérialisables
    assurances_serialisable = {}
    for i in range(len(noms)):
        assurances_serialisable[noms[i]] = assurances[i]
    sabot_liste = []
    for c in sabot:
        sabot_liste.append(list(c))
    # Préparer le dictionnaire final
    data = {
        "argents": argents_serialisable,
        "sabot": sabot_liste,
        "noms": noms,
        "niveaux_robots": niveaux_robots,
        "mains": mains_serialisable,
        "main_banque": main_banque_serialisable,
        "mises": mises_serialisable,
        "splits": splits_serialisable,
        "assurances": assurances_serialisable,
        "mises_deduites": mises_deduites,
        "tour_termine": tour_termine
    }

    # Écrire dans le fichier JSON
    with open("black_jack.json", "w") as f:
        json.dump(data, f, indent=4)

    print(Fore.GREEN +"-- Partie sauvegardée  -- ." +Style.RESET_ALL)


def charger_partie_complete():

    # Charger le fichier JSON
    with open("black_jack.json", "r") as f:
        data = json.load(f)

    # Noms des joueurs
    noms = data["noms"]

    # ARGENTS (au lieu de : [data["argents"][nom] for nom in noms])
    argents = []
    for nom in noms:
        montant = data["argents"][nom]
        argents.append(montant)

    # NIVEAUX ROBOTS
    niveaux_robots = data.get("niveaux_robots", {})

    # MAINS joueurs
    # (au lieu de : [[tuple(c) for c in data["mains"][nom]] for nom in noms])
    mains = []
    for nom in noms:
        main_joueur = []
        for c in data["mains"][nom]:
            main_joueur.append(tuple(c))
        mains.append(main_joueur)

    # MAIN DE LA BANQUE
    # (au lieu de : [tuple(c) for c in data["main_banque"]])
    main_banque = []
    for c in data["main_banque"]:
        main_banque.append(tuple(c))

    # MISES
    mises = []
    for nom in noms:
        mises.append(data["mises"].get(nom, 0))

    # SPLITS
    splits = []
    for nom in noms:
        main_split = data["splits"][nom]
        if main_split:
            nouvelle_main = []
            for c in main_split:
                nouvelle_main.append(tuple(c))
            splits.append(nouvelle_main)
        else:
            splits.append(None)

    # ASSURANCES
    assurances = []
    for nom in noms:
        assurances.append(data["assurances"].get(nom, 0))

    # SABOT
    sabot = []
    for c in data["sabot"]:
        sabot.append(tuple(c))

    # MÉTADONNÉES
    mises_deduites = data.get("mises_deduites", False)
    tour_termine = data.get("tour_termine", False)

    # Si le tour est fini → réinitialiser tout
    if tour_termine:

        # mains vides
        mains = []
        for _ in range(len(noms)):
            mains.append([])

        # banque vide
        main_banque = []

        # réinitialisation mises / splits / assurances
        mises = [0] * len(noms)
        splits = [None] * len(noms)
        assurances = [0] * len(noms)

        # réinitialiser drapeaux
        mises_deduites = False
        tour_termine = False

    return (
        argents,
        sabot,
        noms,
        niveaux_robots,
        mains,
        main_banque,
        mises,
        splits,
        assurances,
        mises_deduites,
        tour_termine
    )



# Configuration des joueurs

def configurer_joueurs():  
    # Je définis une fonction qui va demander combien de joueurs vont participer.
    nb_humains = 0  
    # Je crée une variable pour stocker le nombre de joueurs humains, je la mets à 0 au début.
    while not (1 <= nb_humains <= 5):  
        # Tant que le nombre de joueurs humains n'est pas entre 1 et 5, on redemande.
        val = input(Fore.LIGHTCYAN_EX+"Combien de joueurs humains (1 à 5) ? "+Style.RESET_ALL)  
        # Je demande à l'utilisateur d’entrer combien de joueurs humains il y aura.
        if val.isdigit():  
            # Je vérifie que l'utilisateur a bien écrit un chiffre.
            nb_humains = int(val)  
            # Si oui, je convertis ce chiffre en entier et je le stocke.
    nb_robots = -1  
    # Je crée une variable pour stocker le nombre de robots. Je commence par -1 pour entrer dans la boucle.
    while not (0 <= nb_robots <= 5 - nb_humains):  
        # Je vérifie que le nombre de robots est possible selon le nombre de joueurs humains.
        val = input(Fore.LIGHTCYAN_EX+f"Combien de robots (0 à {5 - nb_humains}) ? "+Style.RESET_ALL)  
        # Je demande combien de robots on veut ajouter.
        if val.isdigit():  
            # Je vérifie que la réponse contient bien uniquement des chiffres.
            nb_robots = int(val)  
            # Si oui, je convertis et j’enregistre.
    print(f"\n {nb_humains} humain(s) et {nb_robots} robot(s) participent.")  
    # J’affiche un récapitulatif du nombre total d’humains et de robots.
    argents = []  
    # Cette liste va contenir l’argent initial de chaque joueur (humain ou robot).
    noms = []  
    # Cette liste va contenir les noms de tous les joueurs.
    niveaux_robots = {}  
    # Ce dictionnaire va associer chaque robot à son niveau (faible, moyen, fort).

    for i in range(nb_humains):  
        # Je fais une boucle pour demander les infos de chaque joueur humain.
        nom = input(Fore.GREEN+f"Nom du joueur {i+1} : "+ Style.RESET_ALL)  
        # Je demande le nom du joueur humain numéro i+1.
        noms.append(nom)  
        # J’ajoute ce nom dans la liste 'noms'.
        montant = 0  
        # Je prépare une variable pour l’argent du joueur.
        while montant <= 0:  
            # Tant que l’argent est inférieur ou égal à zéro, je redemande.
            val = input(Fore.GREEN+f"Montant initial pour {nom} : " +Style.RESET_ALL)  
            # Je demande combien d’argent le joueur veut mettre au départ.
            if val.isdigit():  
                # Je vérifie encore que c'est bien un nombre entier.
                montant = int(val)  
                # Je convertis la valeur en entier.
        argents.append(montant)  
        # J’ajoute le montant dans la liste 'argents'.
    for r in range(nb_robots):  
        # Cette boucle s'occupe maintenant des robots.
        nom_robot = f"Robot {r+1}"  
        # Je crée un nom automatiquement pour chaque robot.
        print(Fore.MAGENTA + f"\nNiveau de compétence pour {nom_robot} :" + Style.RESET_ALL)  
        # J'affiche un titre pour demander le niveau du robot.
        print("1 - Faible")  
        print("2 - Moyen")  
        print("3 - Fort")  
        # J'affiche les choix possibles pour le niveau.
        niveau_choice = 0  
        # Je crée une variable qui va contenir le niveau choisi.
        while not (1 <= niveau_choice <= 3):  
            # Tant que le choix n’est pas entre 1 et 3, je redemande.
            val = input(Fore.MAGENTA +"Choisissez le niveau (1-3) : "+Style.RESET_ALL)  
            # Je demande à l’utilisateur de sélectionner un niveau.
            if val.isdigit():  
                # Je vérifie que c’est bien un chiffre.
                niveau_choice = int(val)  
                # Je convertis la valeur en entier.
        niveaux = {1: "Faible", 2: "Moyen", 3: "Fort"}  
        # Je crée un mini-dictionnaire pour associer niveau numérique → texte.
        niveau = niveaux[niveau_choice]  
        # Je récupère le texte associé au score choisi.
        niveaux_robots[nom_robot] = niveau  
        # Je stocke dans le dictionnaire le niveau du robot.
        noms.append(nom_robot)  
        # J’ajoute le robot dans la liste des noms.
        argents.append(350)  
        # Je donne 350€ automatiquement aux robots.
        print(f"{nom_robot} ajouté avec niveau {niveau} et 350 €")  
        # Je confirme la création du robot.
    return argents, noms, niveaux_robots  
    # Je retourne toutes les informations pour pouvoir les utiliser ailleurs dans le programme.

def ajouter_nouveaux_joueurs(argents_existants, noms_existants, niveaux_robots_existants):
    # Cette fonction permet d'ajouter de nouveaux joueurs (humains ou robots)
    # en partant des listes déjà existantes.

    print(Fore.RED+"\n--- AJOUT DE NOUVEAUX JOUEURS ---"+Style.RESET_ALL)
    # J'affiche un titre pour indiquer le début du processus d'ajout.

    if noms_existants:
        # Si la liste des noms n'est pas vide, on affiche les joueurs actuels.

        print(Fore.MAGENTA+"Joueurs actuels :"+Style.RESET_ALL)
        # Titre pour la liste des joueurs existants.

        for i, nom in enumerate(noms_existants):
            # Je parcours tous les joueurs avec leur index (i).

            niveau_info = f" (niveau: {niveaux_robots_existants.get(nom, 'humain')})" if nom in niveaux_robots_existants or "Robot" in nom else ""
            # Si le nom est un robot, je récupère son niveau.
            # Sinon j'écris "humain".

            print(f"  {nom}{niveau_info} : {argents_existants[i]} €")
            # J'affiche le nom du joueur et son argent.
    places_restantes = 5 - len(noms_existants)
    # Je calcule combien de places il reste, sachant que maximum 5 joueurs.
    if places_restantes == 0:
        # Si aucune place restante :
        print(Fore.Yellow+" Impossible d'ajouter de nouveaux joueurs : limite de 5 joueurs atteinte !"+Style.RESET_ALL)
        # J'affiche un message d'erreur.
        return argents_existants, noms_existants, niveaux_robots_existants
        # Je retourne les listes sans rien changer.
    print(f"\n Places restantes : {places_restantes}")
    # J'affiche le nombre de places encore disponibles.
    nb_nouveaux_humains = -1
    # Variable pour le nombre de nouveaux humains (initialisée à -1 pour entrer dans la boucle).
    while not (0 <= nb_nouveaux_humains <= places_restantes):
        # Tant que le nombre d’humains demandé n’est pas valide :
        val = input(Fore.LIGHTCYAN_EX +f"Combien de NOUVEAUX joueurs humains (0 à {places_restantes}) ? "+Style.RESET_ALL)
        # Je demande combien d'humains on veut ajouter.
        if val.isdigit():
            nb_nouveaux_humains = int(val)
            # Si c’est un chiffre, je le convertis.
    places_apres_humains = places_restantes - nb_nouveaux_humains
    # Je calcule combien de places il reste pour les robots.

    nb_nouveaux_robots = -1
    # Variable pour le nombre de robots à ajouter.
    if places_apres_humains > 0:
        # On peut ajouter des robots seulement s'il reste de la place après les humains.

        while not (0 <= nb_nouveaux_robots <= places_apres_humains):
            # Tant que le nombre n'est pas valide :
            val = input(Fore.LIGHTCYAN_EX+f"Combien de NOUVEAUX robots (0 à {places_apres_humains}) ? "+Style.RESET_ALL)
            # Je demande le nombre de robots.
            if val.isdigit():
                nb_nouveaux_robots = int(val)
                # Je convertis si c'est un nombre valide.
    else:
        nb_nouveaux_robots = 0
        # S'il n'y a plus de place, aucun robot possible.
    nouveaux_argents = argents_existants.copy()
    # Je copie la liste des argents existants pour la modifier sans détruire l’original.
    nouveaux_noms = noms_existants.copy()
    # Pareil pour les noms.
    nouveaux_niveaux = niveaux_robots_existants.copy()
    # Pareil pour les niveaux des robots.

  

    for i in range(nb_nouveaux_humains):
        # Boucle pour ajouter chaque nouveau joueur humain.
        print(Fore.RED+f"\n--- Configuration du nouveau joueur humain {i+1} ---"+Style.RESET_ALL)
        # Je mets un titre pour plus de clarté.
        nom = input(f"Nom du nouveau joueur : ") or f"Joueur {len(nouveaux_noms) + 1}"
        # Je demande le nom. Si l'utilisateur ne met rien, un nom par défaut est donné.
        while nom in nouveaux_noms:
            # Je vérifie que le nom n'existe pas déjà.
            print(" Ce nom est déjà utilisé !")
            # J'affiche un message d'erreur.
            nom = input(f"Nom du nouveau joueur : ") or f"Joueur {len(nouveaux_noms) + 1}"
            # Je redemande un nom.
        nouveaux_noms.append(nom)
        # J'ajoute le nouveau nom à la liste.
        montant = 0
        # Je prépare le montant d'argent.
        while montant <= 0:
            # Tant que le montant n’est pas valide...
            val = input(Fore.GREEN+f"Montant initial pour {nom} : "+Style.RESET_ALL)
            if val.isdigit():
                montant = int(val)
                # Je valide et je convertis.
        nouveaux_argents.append(montant)
        # J'ajoute l'argent du nouveau joueur.
        print(f"{nom} ajouté avec {montant} €")
        # Je confirme son ajout.
    

    for _ in range(nb_nouveaux_robots):
        # Boucle pour ajouter chaque robot.

        nom_robot = f"Robot {len([n for n in nouveaux_noms if 'Robot' in n]) + 1}"
        # Création automatique du nom du robot (Robot 1, Robot 2...).
        print(Fore.MAGENTA+f"\nNiveau de compétence pour {nom_robot} :"+Style.RESET_ALL)
        # J'affiche un message pour choisir le niveau.
        print("1 - Faible")
        print("2 - Moyen")
        print("3 - Fort")
        # Affichage des niveaux possibles.
        niveau_choice = 0
        # Variable pour stocker le choix.

        while not (1 <= niveau_choice <= 3):
            # Tant que le niveau n'est pas valide...
            val = input(Fore.LIGHTMAGENTA_EX+ "Choisissez le niveau (1-3) : " + Style.RESET_ALL)
            if val.isdigit():
                niveau_choice = int(val)
                # Je convertis en entier.
        niveaux = {1: "faible", 2: "moyen", 3: "fort"}
        # Dictionnaire des niveaux.
        niveau = niveaux[niveau_choice]
        # Je récupère le texte associé.
        nouveaux_niveaux[nom_robot] = niveau
        # J'associe le niveau à ce robot.
        nouveaux_noms.append(nom_robot)
        # J'ajoute le robot à la liste des noms.
        nouveaux_argents.append(350)
        # Les robots ont toujours 350€.
        print(f" {nom_robot} ajouté avec niveau {niveau} et 350 €")
        # Confirmation d'ajout.
    if nb_nouveaux_humains > 0 or nb_nouveaux_robots > 0:
        # S'il y a eu au moins un ajout :
        print(f"\n {nb_nouveaux_humains} nouveau(x) humain(s) et {nb_nouveaux_robots} nouveau(x) robot(s) ajouté(s) !")
        # Résumé du nombre ajouté.
        print("Nouvelle composition :")
        # Titre pour la liste finale.
        for i, nom in enumerate(nouveaux_noms):
            # J'affiche chaque joueur avec son infos.
            niveau_info = f" (niveau: {nouveaux_niveaux.get(nom, 'humain')})" if nom in nouveaux_niveaux or "Robot" in nom else ""
            # Si c'est un robot → afficher le niveau.
            print(f"  {nom}{niveau_info} : {nouveaux_argents[i]} €")
            # Affichage du joueur.
    return nouveaux_argents, nouveaux_noms, nouveaux_niveaux
    # Je retourne les nouvelles listes mises à jour.


# Fonctions de jeu (découpées)

def prendre_mises(argents, noms, niveaux_robots, mises, mises_deduites):
    """
    Remplit la liste `mises` (taille = len(noms)) et met à jour `argents`.
    Si mises_deduites=True et que des mises ont déjà été placées, on ne redemande pas.
    """

    # Si la mise non vide et mises_deduites==True 
    if mises_deduites and mises and sum(mises) > 0:
        print(" -- Reprise : mises déjà placées et déduites du solde. -- ")

        # Vérifie que la longueur de mises correspond au nombre de joueurs (len(noms)).

        #Si pas correct, complète avec des 0 ou coupe la liste pour que ça corresponde.
        if len(mises) != len(noms):
            mises = (mises + [0]*len(noms))[:len(noms)]  # complète ou coupe la liste pour correspondre à nb de joueurs

        return mises, argents, True  # retourne les mises existantes, les argents inchangés et un flag True

    # Sinon, phase de mise normale
    mises = []
    print(Fore.LIGHTMAGENTA_EX+ "\n--- PHASE DE MISES ---" + Style.RESET_ALL)

    # Parcourir tous les joueurs
    for i, nom in enumerate(noms):

        # Si le joueur est un robot, on calcule la mise automatiquement selon son niveau
        if "Robot" in nom:
            niveau = niveaux_robots.get(nom, "moyen")         # récupérer le niveau ou "moyen" par défaut
            if niveau == "faible":
                mise = min(random.randint(5, 20), argents[i])  # petite mise aléatoire
            elif niveau == "moyen":
                mise = min(random.randint(15, 35), argents[i])  # mise moyenne aléatoire
            else:
                mise = min(random.randint(25, 50), argents[i])  # mise forte aléatoire
            print(f" {nom} (niveau {niveau}) mise {mise} € automatiquement.")

        # Sinon, c'est un joueur humain : demander la mise
        else:
            mise = 0
            # Tant que la mise n'est pas valide (positive et <= solde)
            while mise <= 0 or mise > argents[i]:
                val = input(f"{nom}, entrez votre mise (solde : {argents[i]} €) : ")
                if val.isdigit():
                    mise = int(val)
                    if mise > argents[i]:
                        print(f" Vous ne pouvez pas miser plus que votre solde ({argents[i]} €)")
        # On déduit la mise du solde du joueur
        argents[i] -= mise
        # Ajouter la mise à la liste des mises
        mises.append(mise)
        # Afficher la mise prise
        print(f" {nom} mise {mise} €")
    # Retourner toutes les mises, l'argent mis à jour et le flag True
    return mises, argents, True


def distribuer_cartes_initiales(sabot, noms, mains, main_banque, deja_reparti=False):
    """
    Si deja_reparti True on suppose que mains et main_banque sont déjà chargées (ne rien faire).
    Sinon on redistribue 2 cartes à chacun + 2 à la banque.
    """
    # Vérifier si les mains ont déjà des cartes
    mains_non_vides = False
    if deja_reparti==True:
        mains_non_vides = False
        for m in mains:
           if len(m) > 0: # si une main contient au moins une carte 
              mains_non_vides = True
        #Si au moins une main n’est pas vide et que la banque a au moins 2 cartes
        if mains_non_vides==True and len(main_banque) >= 2:
           print("\n  Les mains et la banque ont été chargées depuis la sauvegarde — pas de redistribution.")
           return sabot, mains, main_banque

        mains = []
        i = 0
        while i < len(noms):
          mains.append([])
          i += 1

    main_banque = []
    # Boucle pour distribuer les cartes initiales :
    # - La boucle externe répète l’opération 2 fois (chaque joueur et la banque reçoit 2 cartes au total)
    # - La boucle interne parcourt tous les joueurs et leur donne une carte à chaque tour
    # - Ensuite, la banque reçoit également une carte à chaque tour
    # On met à jour le sabot à chaque tirage

    for _ in range(2):
        for i in range(len(noms)):
            carte, sabot = tirer_carte(sabot)
            mains[i].append(carte)
        carte, sabot = tirer_carte(sabot)
        main_banque.append(carte)
    return sabot, mains, main_banque


def offre_assurance(argents, noms, niveaux_robots, mains, main_banque, mises):
    """
    Gère l'offre d'assurance si la banque montre un As.
    - argents : liste des soldes des joueurs
    - noms : liste des noms des joueurs
    - niveaux_robots : dictionnaire nom_robot -> niveau
    - mains : liste des mains des joueurs
    - main_banque : main de la banque
    - mises : mises actuelles des joueurs
    Retourne :
    - argents mis à jour
    - blackjack_banque (bool) : True si la banque a Blackjack immédiat
    - assurance_payee (bool) : True si une assurance a été payée
    - assurances : liste des montants d'assurance placés par chaque joueur
    """

    # Crée une liste d'assurances initialisées à 0 pour tous les joueurs
    assurances = [0] * len(noms)

    # On vérifie si la première carte visible de la banque est un A
    if main_banque and main_banque[0][0] == 'A': # main banque est un list(tuple) 
        print(Fore.LIGHTMAGENTA_EX+"\n---  OFFRE D'ASSURANCE ---" + Style.RESET_ALL)

        # Boucle sur tous les joueurs
        for i, nom in enumerate(noms):

            # Si le joueur n'a pas misé, il n'a rien à faire
            if not (mises[i] > 0):
                assurances[i] = 0
            else:
                # Montant maximum de l'assurance = moitié de la mise
                max_assurance = mises[i] // 2 #par defaut prens moitie de la mise 

                # Les robots déclinent automatiquement l'assurance ( prends  pas)
                if "Robot" in nom:
                    print(f" {nom} décline l'assurance automatiquement.")
                else:
                    # Pour un humain, on demande s'il veut prendre l'assurance
                    rep = input(
                        f"{nom}, la banque montre un AS. "
                        f"Voulez-vous une assurance (½ de la mise = {max_assurance} €) ? (o/n) : "
                    ).lower()

                    # Si oui et qu'il a assez d'argent
                    if rep == 'o' and argents[i] >= max_assurance:
                        assurances[i] = max_assurance
                        argents[i] -= max_assurance  # on retire le montant du solde
                        print(f" {nom} prend l'assurance de {max_assurance} €.")
                    else:
                        # Si joueur veut mais n'a pas assez d'argent
                        if rep == 'o' and argents[i] < max_assurance:
                            if argents[i] > 0:
                                print(f"{nom} n'a pas assez pour l'assurance ({argents[i]} € disponibles) — assurance refusée.")
                            else:
                                print(f" {nom} n'a pas d'argent pour l'assurance.")

        # Vérification si la banque a un Blackjack immédiat (As + 10 ou figure)

        # On récupère la valeur de la carte cachée de la banque si elle existe
        if len(main_banque) > 1:
                carte_cachee_val = main_banque[1][0]  # deuxième carte de la banque
        else:
                carte_cachee_val = None  # pas de carte cachée

        banque_blackjack_immediat = (
            carte_cachee_val in ['10', 'J', 'Q', 'K'] and len(main_banque) == 2
        )

        # Si la banque a Blackjack
        if banque_blackjack_immediat:
            total_banque = valeur_main(main_banque)
            print("\n La banque a un BLACKJACK !")

            # Payer les assurances aux joueurs qui en ont pris
            for i, nom in enumerate(noms):
                if assurances[i] > 0:
                    gain = assurances[i] * 3  # assurance payée 2:1
                    argents[i] += gain
                    print(f" {nom} gagne : +{gain - assurances[i]} € (assurance payée 2:1).")
                else:
                    print(f" {nom} n'avait pas pris d'assurance.")

            # Résolution des mises normales en cas de Blackjack banque
            for i, nom in enumerate(noms):
                if mises[i] > 0:
                    total_j = valeur_main(mains[i])
                    joueur_blackjack = (len(mains[i]) == 2 and total_j == 21)

                    if joueur_blackjack:
                        argents[i] += mises[i]  # égalité → mise rendue
                        print(f" {nom} a BLACKJACK aussi → égalité. Mise rendue ({mises[i]} €).")
                    else:
                        print(f" {nom} perd sa mise de {mises[i]} € (la banque a Blackjack).")

            # Fin immédiate de la fonction, car tour terminé
            return argents, True, True, assurances

        # Si la banque n'a pas de Blackjack
        print("\n La banque n'a pas de Blackjack. Les assurances sont perdues.")

    # Retour général si pas de Blackjack banque
    return argents, False, False, assurances




def jouer_tour_joueurs(argents, noms, niveaux_robots, mains, main_banque, sabot, mises, splits, assurances):
    # Liste des joueurs encore actifs dans le tour (True = peut jouer)
    actifs = [True] * len(noms)
    # Liste pour savoir si un joueur a abandonné
    abandons = [False] * len(noms)

    # Tant qu'il reste au moins un joueur actif
    while any(actifs):

        for i in range(len(noms)):
            # On vérifie si le joueur i est actif
            if not actifs[i]:
                do_turn = False  # joueur inactif → pas de tour
            else:
                do_turn = True  # joueur actif → on joue

            if do_turn:
                # Affiche la table avec la banque (1ère carte cachée)
                afficher_table(main_banque, noms, mains, cacher_banque=True)

                # Si la main du joueur est vide, on le désactive
                if not mains[i]:
                    actifs[i] = False
                    do_turn = False

            if do_turn:
                # Calcul du total de la main du joueur
                total = valeur_main(mains[i])

                # Si dépasse 21 → perte automatique
                if total > 21:
                    print(f" {noms[i]} dépasse 21 !")
                    actifs[i] = False
                    do_turn = False

            if do_turn:
                # Déterminer l'action selon robot ou humain
                if "Robot" in noms[i]:
                    # Choix selon le niveau du robot
                    niveau = niveaux_robots.get(noms[i], "moyen")
                    if niveau == "faible":
                        choix = strategie_robot_faible(mains[i], main_banque[0], argents[i], mises[i])
                    elif niveau == "moyen":
                        choix = strategie_robot_moyen(mains[i], main_banque[0], argents[i], mises[i])
                    else:
                        choix = strategie_robot_fort(mains[i], main_banque[0], argents[i], mises[i])
                    print(f" {noms[i]} (niveau {niveau}) choisit : {choix}")

                else:
                    # Humain : on affiche un conseil puis on demande le choix
                    conseil, raison = conseiller_action(mains[i], main_banque[0])
                    print(Fore.YELLOW+ f" Conseil : {conseil.upper()} → {raison}"+ Style.RESET_ALL)
                    choix = input(Fore.BLUE+ f"{noms[i]}, tirer (t), rester (r), doubler (d), abandonner (a) ou pause (p) ? "+Style.RESET_ALL).lower()

                    if choix == "p":
                        # Pause du jeu : sauvegarde complète
                        sauvegarder_partie_complete(argents, sabot, noms, niveaux_robots, mains, main_banque, mises, splits, assurances, mises_deduites=True, tour_termine=False)
                        print(" Partie mise en pause. Vous pouvez reprendre plus tard.")
                        exit()

               
                # Tirer une carte
                if choix in ["t", "tirer"]:
                    carte, sabot = tirer_carte(sabot)
                    mains[i].append(carte)
                    print(f" {noms[i]} tire : {carte[0]+carte[1]}")

                    if valeur_main(mains[i]) > 21:
                        print(f" {noms[i]} dépasse 21 !")
                        actifs[i] = False

                # Rester : joueur conserve sa main
                elif choix in ["r", "rester"]:
                    print(f" {noms[i]} reste avec {valeur_main(mains[i])} points")
                    actifs[i] = False

                # Doubler : on double la mise et on tire une seule carte
                elif choix in ["d", "doubler"]:
                    if argents[i] >= mises[i]:
                        argents[i] -= mises[i]          # retire la mise supplémentaire
                        mises[i] *= 2                    # double la mise
                        carte, sabot = tirer_carte(sabot)
                        mains[i].append(carte)
                        print(f" {noms[i]} double sa mise et tire : {carte[0]+carte[1]}")
                        afficher_table(main_banque, noms, mains, cacher_banque=True)
                        print(f" Mise doublée à {mises[i]} €")
                        actifs[i] = False

                        if valeur_main(mains[i]) > 21:
                            print(f" {noms[i]} dépasse 21 !")
                    else:
                        print(" Pas assez d'argent pour doubler.")

                # Abandonner : récupérer la moitié de la mise
                elif choix in ["a", "abandonner"]:
                    moitie_mise = mises[i] // 2
                    argents[i] += moitie_mise
                    abandons[i] = True
                    actifs[i] = False
                    mises[i] = 0
                    print(f" {noms[i]} récupère {moitie_mise} € (abandon)")

           
            # Si le joueur a splitté sa main et qu'il a fini la première main
            if splits[i] is not None and not actifs[i]:
                print(f"\n {noms[i]} joue maintenant sa 2e main :")
                main2 = splits[i]
                carte, sabot = tirer_carte(sabot)
                main2.append(carte)

                actifs2 = True

                while actifs2:
                    afficher_main(noms[i] + " (main 2)", main2)
                    total2 = valeur_main(main2)

                    if total2 > 21:
                        print(f" {noms[i]} (main 2) dépasse 21 !")
                        actifs2 = False
                    else:
                        # Choix robot ou humain
                        if "Robot" in noms[i]:
                            niveau = niveaux_robots.get(noms[i], "moyen")
                            if niveau == "faible":
                                choix2 = strategie_robot_faible(main2, main_banque[0], argents[i], mises[i])
                            elif niveau == "moyen":
                                choix2 = strategie_robot_moyen(main2, main_banque[0], argents[i], mises[i])
                            else:
                                choix2 = strategie_robot_fort(main2, main_banque[0], argents[i], mises[i])
                            print(f" {noms[i]} (main 2) choisit : {choix2}")
                        else:
                            choix2 = input(f"{noms[i]} (main 2), tirer (t) ou rester (r) ? ").lower()

                        if choix2 == "t":
                            carte, sabot = tirer_carte(sabot)
                            main2.append(carte)
                            print(f" {noms[i]} (main 2) tire : {carte[0]+carte[1]}")
                            afficher_table(main_banque, noms, mains, cacher_banque=True)

                            if valeur_main(main2) > 21:
                                print(f" {noms[i]} (main 2) dépasse 21 !")
                                actifs2 = False
                        else:
                            print(f"{noms[i]} (main 2) reste.")
                            actifs2 = False

    # On retourne toutes les informations mises à jour pour la suite
    return argents, mains, mises, sabot, splits, assurances


def tour_banque_et_resultats(argents, noms, mains, main_banque, sabot, mises):
    # Affiche un titre pour indiquer le tour de la banque
    print(Fore.LIGHTMAGENTA_EX+"\n--- TOUR DE LA BANQUE ---"+ Style.RESET_ALL)
    # Affiche la table complète avec les mains des joueurs et de la banque (banque visible)
    time.sleep(0.6)  # Pause courte pour rendre le déroulement plus lisible

   
    # La banque tire des cartes tant que son total est inférieur à 17
    while valeur_main(main_banque) < 17:
        # Tire une carte du sabot
        carte, sabot = tirer_carte(sabot)
        main_banque.append(carte)  # Ajoute la carte à la main de la banque
        print(f" La banque tire : {carte[0] + carte[1]}")  # Affiche la carte tirée
        time.sleep(0.6)  # Pause pour effet visuel
        afficher_table(main_banque, noms, mains, cacher_banque=False)  # Mise à jour de l'affichage

    # Calcul du total final de la banque
    total_banque = valeur_main(main_banque)
    print(f"Main finale de la banque ({total_banque} points).")

    for i in range(len(noms)):
        # On ne traite que les joueurs qui ont misé (mises[i] != 0)
        if mises[i] != 0:
            # Calcul du total de la main du joueur
            total_joueur = valeur_main(mains[i])

            # Cas 1 : le joueur dépasse 21 → il perd automatiquement
            if total_joueur > 21:
                print(f" {noms[i]} a perdu (dépasse 21)")

            # Cas 2 : le joueur gagne
            # Soit la banque dépasse 21, soit le joueur a un total supérieur
            elif total_banque > 21 or total_joueur > total_banque:
                gain = mises[i] * 2  # paiement 1:1 + mise initiale
                argents[i] += gain
                print(f" {noms[i]} gagne {gain} € (total {argents[i]} €)")

            # Cas 3 : égalité → la mise est rendue
            elif total_joueur == total_banque:
                argents[i] += mises[i]
                print(f" Égalité pour {noms[i]} → mise rendue ({mises[i]} €)")

            # Cas 4 : joueur perd (total inférieur à la banque et ≤ 21)
            else:
                print(f" {noms[i]} perd sa mise de {mises[i]} €")

    # Affiche la table finale avec toutes les mains pour récapitulation
    afficher_table(main_banque, noms, mains, cacher_banque=False)

    # Retourne les argents mis à jour et le sabot (modifié par les tirages)
    return argents, sabot

def afficher_regles():
    print(Fore.MAGENTA +"\n=== RÈGLES DU BLACKJACK ===\n")
    print()
    print(Fore.MAGENTA +"1️ /  Objectif :" + Style.RESET_ALL+" Atteindre un total de 21 points ou s'en approcher sans le dépasser.")
    print()
    print(Fore.MAGENTA +"2️ /  Les cartes :"+ Style.RESET_ALL)
    print("    - Les cartes de 2 à 10 valent leur valeur.")
    print("    - Les figures (Valet, Dame, Roi) valent 10 points.")
    print("    - L'As vaut 1 ou 11 points selon ce qui vous avantage.")
    print()
    print(Fore.MAGENTA +"3️ /  Déroulement :"+ Style.RESET_ALL)
    print("    - Chaque joueur reçoit 2 cartes.")
    print("    - Vous pouvez choisir de :")
    print("        • Tirer (prendre une carte supplémentaire)")
    print("        • Rester (ne plus prendre de carte)")
    print("        • Doubler (doubler la mise et tirer une seule carte)")
    print("        • Abandonner (perdre la moitié de la mise)")
    print()
    print(Fore.MAGENTA +"4️ /  La banque :"+ Style.RESET_ALL)
    print("    - La banque tire jusqu’à atteindre au moins 17 points.")
    print("    - Si la banque dépasse 21, tous les joueurs restants gagnent.")
    print()
    print(Fore.MAGENTA +"5️ /  Le BLACKJACK :"+ Style.RESET_ALL)
    print("    - Si vous avez un As + une carte valant 10 points dès le début, c’est un BLACKJACK !")
    print("    - Il bat toutes les autres mains sauf un autre Blackjack (égalité).")
    print()
    print(Fore.MAGENTA +"6️ /  L’ASSURANCE :"+ Style.RESET_ALL)
    print("    - Si la carte visible de la banque est un As, une option d'assurance est proposée.")
    print("    - Vous pouvez miser la moitié de votre mise initiale en assurance.")
    print("    - Si la banque fait un Blackjack, l’assurance paie 2:1 (vous récupérez le double).")
    print("    - Si la banque n’a pas Blackjack, vous perdez cette assurance.")
    print()
    print(Fore.MAGENTA +"7️ /  Fin du tour :"+ Style.RESET_ALL)
    print("    - Le joueur le plus proche de 21 sans le dépasser gagne.")
    print("    - En cas d’égalité avec la banque, la mise est rendue.")
    print()
    print(Fore.MAGENTA +"\nBonne chance et jouez de façon responsable !\n"+ Style.RESET_ALL)


# ---------------------------
# Lancement_jeu() — appelle les fonctions
# ---------------------------


def lancement_jeu():
    # logo ajouter d apres des recherche sur Internet ( trouve logo pret )
    logo = """
                .------.            _     _            _    _            _     
                |A_  _ |.          | |   | |          | |  (_)          | |    
                |( \/ ).-----.     | |__ | | __ _  ___| | ___  __ _  ___| | __ 
                | \  /|K /\  |     | '_ \| |/ _` |/ __| |/ / |/ _` |/ __| |/ / 
                |  \/ | /  \ |     | |_) | | (_| | (__|   <| | (_| | (__|   <  
                `-----| \  / |     |_.__/|_|\__,_|\___|_|\_\ |\__,_|\___|_|\_\\ 
                      |  \/ K|                            _/ |                 
                      `------'                           |__/                 
            
                     ===  BLACK JACK MULTI-JOUEURS (HUMAINS + ROBOTS) ===
            """
    largeur = 80      # largeur de la console (choisis ce que tu veux)
    print(Fore.YELLOW + logo.center(largeur) + Style.RESET_ALL)

     # 👇 Nouvelle partie : proposer d'afficher les règles
    
    question = " Voulez-vous voir les règles du jeu ? (o/n) : "
    question = f"\n{'='*85}\n{question.center(85)}\n{'='*85}\n"
    voir_regles = input(Fore.CYAN +question+Style.RESET_ALL).lower()

    if voir_regles in ["o", "oui"]:
        afficher_regles()
        input("Appuyez sur Entrée pour"+Fore.RED +" continuer..." + Style.RESET_ALL)
    ligne = "=" * 85
    texte = "Charger une partie sauvegardée ? (o/n) : "

    question = (
        Fore.LIGHTCYAN_EX +
        f"\n{ligne}\n{texte.center(85)}\n{ligne}\n" +
        Style.RESET_ALL
    )
    reprendre = input(question).lower()

    if reprendre == "o":
        try:
            argents, sabot, noms, niveaux_robots, mains, main_banque, mises, splits, assurances, mises_deduites, tour_termine = charger_partie_complete()
            print(" Partie chargée.")
        except FileNotFoundError:
            print(Fore.RED+ " Aucune sauvegarde trouvée — nouvelle partie." + Style.RESET_ALL)
            argents, noms, niveaux_robots = configurer_joueurs()
            sabot = creer_sabot()
            mains = []
            for i in range(len(noms)):
               mains.append([])

            main_banque = []
            mises = [0] * len(noms)
            splits = [None] * len(noms)
            assurances = [0] * len(noms)
            mises_deduites = False
    else:
        argents, noms, niveaux_robots = configurer_joueurs()
        sabot = creer_sabot()
        mains = []
        for i in range(len(noms)):
               mains.append([])
        main_banque = []
        mises = [0] * len(noms)
        splits = [None] * len(noms)
        assurances = [0] * len(noms)
        mises_deduites = False

    montants_initiaux = argents.copy()
    fin = False

    # boucle principale
    while not fin and sum(argents) > 0:
        
        T = "---  NOUVEAU TOUR  ---"
        ligne = "=" * 85

        titre = (
            Fore.LIGHTGREEN_EX +
            f"\n{ligne}\n{T.center(85)}\n{ligne}\n" +
            Style.RESET_ALL
        )

        print(titre)

        # flag qui indique qu'on doit sauter le reste du tour et recommencer (ou terminer)
        skip_to_next_round = False

        # proposition d'ajout de joueurs si possible
        if len(noms) < 5:
            T = "Voulez-vous ajouter de nouveaux joueurs pour ce tour ? (o/n)"
            question_ajout = (
                Fore.LIGHTCYAN_EX +
                f"\n{ligne}\n{T.center(85)}\n{ligne}\n" +
                Style.RESET_ALL
            )

            ajouter = input(question_ajout).lower()

            if ajouter == "o":
                argents, noms, niveaux_robots = ajouter_nouveaux_joueurs(argents, noms, niveaux_robots)
                montants_initiaux = argents.copy()
                # adapter tailles des listes
                mains = []
                for i in range(len(noms)):
                     mains.append([])
                main_banque = []
                mises = [0] * len(noms)
                splits = [None] * len(noms)
                assurances = [0] * len(noms)
        else:
            print(" Limite de 5 joueurs atteinte, impossible d'ajouter de nouveaux joueurs.")

        # affichage soldes
        print(Fore.LIGHTMAGENTA_EX +"\n---  SOLDES ACTUELS ---"+Style.RESET_ALL)
        for i in range(len(argents)):
            niveau_info = f" (niveau: {niveaux_robots.get(noms[i], 'humain')})" if noms[i] in niveaux_robots or "Robot" in noms[i] else ""
            print(f"{noms[i]}{niveau_info} : {argents[i]} €")

        # prises des mises
        mises, argents, mises_deduites = prendre_mises(argents, noms, niveaux_robots, mises, mises_deduites)

        # distribution initiale (ne pas redéaler si reprise)
        deja_reparti = any(len(m) > 0 for m in mains) and len(main_banque) >= 2  #Hajar
        sabot, mains, main_banque = distribuer_cartes_initiales(sabot, noms, mains, main_banque, deja_reparti)
        

        # offre d'assurance (peut terminer le tour si banque blackjack)
        argents, tour_termine, banque_blackjack, assurances = offre_assurance(argents, noms, niveaux_robots, mains, main_banque, mises)

        if tour_termine:
            # on sauvegarde l'état tel quel (tour terminé)
            sauvegarder_partie_complete(argents, sabot, noms, niveaux_robots, mains, main_banque, mises, splits, assurances, mises_deduites=True, tour_termine=True)

            action = input(Fore.LIGHTCYAN_EX+"\nVoulez-vous jouer un autre tour, mettre en pause ou quitter ? (jouer/pause/quitter) : "+Style.RESET_ALL).lower()

            if action == "pause":
                sauvegarder_partie_complete(argents, sabot, noms, niveaux_robots, mains, main_banque, mises, splits, assurances, mises_deduites=True, tour_termine=True)
                print(Fore.LIGHTRED_EX+" Partie mise en pause. Vous pouvez relancer le jeu plus tard."+ Style.RESET_ALL)
                fin = True
                skip_to_next_round = True

            elif action == "quitter":
                print(Fore.LIGHTWHITE_EX +" Fin de partie. Merci d'avoir joué !"+ Style.RESET_ALL)
                fin = True
                skip_to_next_round = True

            elif action == "jouer":
                # réinitialiser pour un nouveau tour
                mains = []
                for i in range(len(noms)):
                     mains.append([])
                main_banque = []
                mises = [0] * len(noms)
                splits = [None] * len(noms)
                assurances = [0] * len(noms)
                mises_deduites = False
                skip_to_next_round = True

            else:
                print("Commande non reconnue. On passe au tour suivant.")
                skip_to_next_round = True

        # Si on doit sauter le reste du tour (pause/quitter/rejouer suite assurance), on n'exécute pas la suite
        if not skip_to_next_round:
            # tour des joueurs (inclut split)
            argents, mains, mises, sabot, splits, assurances = jouer_tour_joueurs(argents, noms, niveaux_robots, mains, main_banque, sabot, mises, splits, assurances)

            # tour banque + résultats
            argents, sabot = tour_banque_et_resultats(argents, noms, mains, main_banque, sabot, mises)

            # bilan du tour
            print( Fore.RED +"\n---  BILAN FINAL DU TOUR ---"+ Style.RESET_ALL)
            for i, nom in enumerate(noms):
                niveau_info = f" (niveau: {niveaux_robots.get(nom, 'humain')})" if nom in niveaux_robots or "Robot" in nom else ""
                print(f"{nom}{niveau_info} : {argents[i]} € (initial: {montants_initiaux[i]} €)")

            # sauvegarde de fin de tour (mains resets)
           
                     # Création des listes vides ou initialisées
            mains_vide = []
            for i in range(len(noms)):
               mains_vide.append([])

            mises_vide = []
            for i in range(len(noms)):
               mises_vide.append(0)

            splits_vide = []
            for i in range(len(noms)):
                splits_vide.append(None)

            assurances_vide = []
            for i in range(len(noms)):
                  assurances_vide.append(0)

            # Appel de la fonction avec ces listes
            sauvegarder_partie_complete(
                argents,
                sabot,
                noms,
                niveaux_robots,
                mains_vide,
                [],
                mises_vide,
                splits_vide,
                assurances_vide,
                mises_deduites=False,
                tour_termine=True
            )

            # réinitialisation pour le prochain tour
            mises_deduites = False

            # demander si on continue
            continuer = input(Fore.CYAN+"\nVoulez-vous jouer un autre tour ? (o/n) : " + Style.RESET_ALL).lower()
            if continuer != "o":
                fin = True

    # fin de la boucle principalen

    print(Fore.RED +"\n--- FIN DE PARTIE ---" + Style.RESET_ALL)
    for i, nom in enumerate(noms):
        difference = argents[i] - montants_initiaux[i]
        symbole = "+" if difference >= 0 else ""
        niveau_info = f" (niveau: {niveaux_robots.get(nom, 'humain')})" if nom in niveaux_robots or "Robot" in nom else ""
        print(f"{nom}{niveau_info} : {argents[i]} € (initial {montants_initiaux[i]} €) {symbole}{difference} €")
    print(Fore.YELLOW+"Merci d'avoir joué ! " + Style.RESET_ALL)

    
# ---------------------------
# Programme Principal : 
# ---------------------------


lancement_jeu()

