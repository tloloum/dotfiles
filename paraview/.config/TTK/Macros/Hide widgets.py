# Macro ParaView : masque tous les widgets interactifs (plans de Slice/Clip,
# sphères, lignes…) qui restent affichés dans la vue.
# Apparaît comme bouton « Hide widgets » dans la barre d'outils Macros.
# Dossier des macros = dossier des réglages du build ttk-paraview (~/.config/TTK).
from paraview.simple import *
from paraview import servermanager

# widgets des sources/filtres (équivalent de HideInteractiveWidgets pour chacun)
for src in GetSources().values():
    try:
        HideInteractiveWidgets(proxy=src)
    except Exception:
        pass

# widgets restés accrochés aux représentations
for rep in servermanager.ProxyManager().GetProxiesInGroup("representations").values():
    rep.SMProxy.InvokeEvent("UserEvent", "HideWidget")

Render()
