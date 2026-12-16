import os
import sys
import pymupdf
import re

# Fonction 1: Parcours recursif et affichage des PDF
dico = {}

def parcours(repertoire):
    liste = os.listdir(repertoire) #listdir sert à récuperer tout le contenu du dossier équivalent ls
    for fichier in liste :
        chemin = os.path.join(repertoire, fichier)
        if os.path.isdir(chemin) :
            if os.access(chemin, os.X_OK) and os.access(chemin, os.R_OK) :
                parcours(chemin)
        elif fichier.lower().endswith(".pdf"):
            dico[chemin] = []


# Fonction 2: Recuperation du texte des PDF
def lireTexte(chemin):
    doc = pymupdf.open(chemin)
    texte = ""
    for page in doc :
        texte += page.get_text()
    doc.close()
    return texte.replace("\xa0", " ")


# Fonction 3: Detecter les entêtes et remplir la liste de listes
def extraireEntetes(texte):
    liste = []
    for ligne in texte.split("\n") :
        motif = re.compile(r"^(\d{1,2}(?:\.\d{1,2})?(?: ?[.:])?)\s+(.+)$")
        resultat = motif.match(ligne.strip())
        if resultat :
            numero = resultat.group(1)
            entete = resultat.group(2).rstrip(" :")
            liste.append([numero, entete, ""])
        elif len(liste) > 0:
            liste [-1][2] += ligne + "\n"
    return liste


# Fonction 4: Mots-clefs et fichier résultat
def contientUnMot(entete, mots):
    entete = entete.lower()
    for mot in mots :
        if mot in entete :
            return True
    return False

# Programme principal
parcours(sys.argv[1])
for chemin in dico:
    texte = lireTexte(chemin)
    dico[chemin] = extraireEntetes(texte)

mots = [mot.lower() for mot in sys.argv[2:]] 
fd = open("resultat.txt", "w", encoding="utf-8")
nb = 0
for (chemin, liste) in dico.items():
    for (numero, entete, texte) in liste:
        if contientUnMot(entete, mots):
            nb += 1
            print("\n")
            print(chemin)
            print(numero, entete)
            print(texte)
            reponse = input("Garder ce passage ? (o/n) ")
            if reponse.lower() == "o":
                fd.write(numero + " " + entete + " (" + chemin + ")\n")
                fd.write(texte + "\n")
fd.close()

if nb == 0 :
    print("Aucun entête ne contient ces mots-clefs.")
else :
    print(nb, "passages proposés, les passages validés sont dans resultat.txt")