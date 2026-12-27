#!/usr/bin/env python3
"""Commande « cookoryx » pour a-Shell : prend la dernière version publiée de
Cookoryx, puis laisse siboot l'installer par-dessus l'ancienne (les données
restent). Sans nouveauté, elle fait seulement le renouvellement habituel.

siboot garde l'IPA d'où vient chaque app et la signe de nouveau quand le
certificat noté ne correspond plus : on remplace donc cette IPA, puis on vide
le certificat noté. Une installation interrompue reprend au lancement suivant."""

import hashlib
import json
import os
import sys

MANIFEST = os.environ.get("COOKORYX_MANIFEST", "https://raw.githubusercontent.com/Llucien13/cookoryx-app/main/version.json")
APP_ID = "com.cookoryx.app"
SIBOOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".siboot", "app")


def build():
    with open(os.path.join(SIBOOT, "current"), encoding="utf-8") as f:
        return os.path.join(SIBOOT, f.read().strip())


def entry(install):
    return next((e for e in install.installed() if e.original_id == APP_ID), None)


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            digest.update(chunk)
    return digest.hexdigest()


def prepare(catalog, install, state):
    """La version à installer, ou None s'il n'y a rien de nouveau."""
    app = entry(install)
    if app is None or not app.ipa:
        print("Cookoryx n'a pas été installée avec siboot : installe-la d'abord une fois.")
        return None
    note = state.path("cookoryx.json.tmp")
    try:
        catalog.fetch(MANIFEST, note, lambda done, total: None)
        with open(note, encoding="utf-8") as f:
            latest = json.load(f)
    finally:
        if os.path.exists(note):
            os.remove(note)
    if latest["version"] == app.version:
        print("Cookoryx %s est à jour." % app.version)
        return None
    if not os.path.isfile(app.ipa) or sha256(app.ipa) != latest["sha256"]:
        print("Téléchargement de Cookoryx %s..." % latest["version"])
        part = app.ipa + ".part"
        _, got = catalog.fetch(latest["url"], part, lambda done, total: None)
        if got != latest["sha256"] or not catalog.is_zip(part):
            os.remove(part)
            raise ValueError("fichier incomplet, nouvel essai au prochain passage")
        os.replace(part, app.ipa)
    app.cert_serial = ""
    install.remember(app)
    return latest["version"]


def main():
    try:
        sys.path.insert(0, build())
        from siboot import catalog, install, launcher, state
    except (OSError, ImportError):
        print("siboot n'est pas installé : ouvre a-Shell et recolle sa ligne d'installation.")
        return 1
    version = None
    try:
        version = prepare(catalog, install, state)
    except Exception as e:  # Le renouvellement doit avoir lieu même si la mise à jour échoue.
        print("Mise à jour impossible (%s)." % e)
    code = launcher.run(["refresh"], build)
    from siboot import install  # launcher recharge les modules
    app = entry(install)
    if version and app is not None and app.cert_serial:
        app.version = version
        install.remember(app)
        print("Cookoryx %s est installée." % version)
    return code


if __name__ == "__main__":
    sys.exit(main())
