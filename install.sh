#!/bin/sh
# À coller une fois dans a-Shell ou a-Shell mini, siboot étant déjà installé :
#   curl -fsSL https://raw.githubusercontent.com/Llucien13/cookoryx-app/main/install.sh | sh
# Ajoute la commande « cookoryx » (mise à jour puis renouvellement) et la lance.
BIN="$HOME/Documents/bin"
mkdir -p "$BIN"
rm -f "$BIN/cookoryx.new"
curl -fsSL --connect-timeout 20 -o "$BIN/cookoryx.new" "${COOKORYX_BASE:-https://raw.githubusercontent.com/Llucien13/cookoryx-app/main}/cookoryx.py"
if [ -s "$BIN/cookoryx.new" ]; then
  mv "$BIN/cookoryx.new" "$BIN/cookoryx"
  chmod 755 "$BIN/cookoryx"
  echo "La commande cookoryx est installée."
else
  echo "Téléchargement impossible : vérifie le Wi-Fi et recolle la ligne."
fi
if [ -f "$BIN/cookoryx" ]; then
  python3 "$BIN/cookoryx"
fi
