#!/usr/bin/env bash
# Ouvre/ferme le popup RAM (clic sur la stat mémoire de polybar, ou clic dans le popup pour le fermer).
if timeout 2 eww active-windows 2>/dev/null | grep -q '^mem'; then
  eww close mem
else
  python3 ~/.config/eww/scripts/popup.py mem
fi
