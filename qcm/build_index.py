#!/usr/bin/env python3
"""Régénère qcm/index.json (liste des QCM) et vérifie chaque fichier.
Usage : python3 qcm/build_index.py   (à relancer après avoir ajouté un QCM)"""
import json, os, sys

dossier = os.path.dirname(os.path.abspath(__file__))
fichiers = [f for f in os.listdir(dossier) if f.endswith(".json") and f != "index.json"]
UNIVERS = ["globales", "mesure", "proba", "edo"]   # ordre d'affichage des univers
def cle(f):
    d = json.load(open(os.path.join(dossier, f), encoding="utf-8"))
    return (UNIVERS.index(d["univers"]) if d.get("univers") in UNIVERS else 99, d.get("ordre", 99), f)
ok = True
fichiers.sort(key=cle)   # champ facultatif « ordre » dans chaque JSON
for f in fichiers:
    d = json.load(open(os.path.join(dossier, f), encoding="utf-8"))
    if d.get("id") != f[:-5]:
        print(f"{f} : l'id doit être « {f[:-5]} »"); ok = False
    for cle in ("univers", "nom", "questions"):
        if cle not in d:
            print(f"{f} : champ « {cle} » manquant"); ok = False
    for i, q in enumerate(d.get("questions", []), 1):
        if len(q.get("choix", [])) < 2 or not isinstance(q.get("reponse"), int) or not 0 <= q["reponse"] < len(q["choix"]):
            print(f"{f} : question {i} invalide (choix / reponse)"); ok = False
if not ok:
    sys.exit(1)
json.dump(fichiers, open(os.path.join(dossier, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"index.json : {len(fichiers)} QCM")
