#!/usr/bin/env python3
"""Ouvre un popup eww sous le pointeur, sur l'écran où l'on a cliqué.

Usage : popup.py <fenêtre>

Appelé par les scripts toggle-*.sh au clic sur un module polybar : la position
ne dépend donc plus de la largeur des modules (qui change d'un PC à l'autre).
Pointeur dans la moitié droite de l'écran → le popup s'étend vers la gauche
(bord droit sous le pointeur), sinon vers la droite : il reste toujours visible.
"""
import subprocess
import sys

import gi

gi.require_version("Gdk", "3.0")
from gi.repository import Gdk  # noqa: E402

Y = 38       # px sous le haut de l'écran (barre polybar + marge)
MARGIN = 40  # le popup déborde un peu au-delà du pointeur

window = sys.argv[1]
display = Gdk.Display.get_default()
_, px, py = display.get_default_seat().get_pointer().get_position()

# même indexation d'écrans que celle d'eww (GTK 3)
screen = 0
for i in range(display.get_n_monitors()):
    g = display.get_monitor(i).get_geometry()
    if g.x <= px < g.x + g.width and g.y <= py < g.y + g.height:
        screen = i
        break
g = display.get_monitor(screen).get_geometry()

# avec l'ancre « top right », eww attend un décalage négatif pour aller vers la gauche
if px - g.x >= g.width / 2:
    anchor, x = "top right", min(0, int(px + MARGIN - (g.x + g.width)))
else:
    anchor, x = "top left", max(0, int(px - g.x - MARGIN))

# « --pos=… » (et pas « --pos … ») : sinon un x négatif serait pris pour une option
subprocess.run(["eww", "open", window, "--screen", str(screen),
                "--anchor", anchor, f"--pos={x}x{Y}"], check=False)
