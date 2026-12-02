#!/usr/bin/env bash
# Ouvre/ferme le popup CPU par cœur (clic sur la stat CPU de polybar, ou clic dans le popup pour le fermer).
if timeout 2 eww active-windows 2>/dev/null | grep -q '^cpu'; then
  eww close cpu
else
  python3 ~/.config/eww/scripts/popup.py cpu
fi
