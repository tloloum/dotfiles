#!/usr/bin/env bash
# Hook Claude Code (Stop / Notification) : notification dunst quand Claude a fini
# ou attend une réponse ; clic sur la notification → focus de la fenêtre alacritty
# où tourne Claude (i3 bascule sur son espace de travail).
# Textes en anglais ; icône : icons/claude.svg (glyphe cod-claude de Nerd Fonts).
#
# Branché dans ~/.claude/settings.json (hooks Stop et Notification).
# La fenêtre est identifiée par $WINDOWID, posé par alacritty pour les process qu'il lance.

input=$(cat)
event=$(jq -r '.hook_event_name // empty' <<<"$input")
cwd=$(jq -r '.cwd // empty' <<<"$input")
msg=$(jq -r '.message // empty' <<<"$input")
project=$(basename "${cwd:-$PWD}")

win="${WINDOWID:-}"

# fenêtre déjà au premier plan : on la regarde, inutile de notifier
if [ -n "$win" ]; then
  active=$(xprop -root _NET_ACTIVE_WINDOW 2>/dev/null | grep -oE '0x[0-9a-f]+')
  [ -n "$active" ] && [ $((active)) -eq "$win" ] && exit 0
fi

# espace de travail i3 qui contient la fenêtre (pour le texte de la notification)
ws=""
if [ -n "$win" ]; then
  ws=$(i3-msg -t get_tree 2>/dev/null | jq -r --argjson w "$win" '
    first(.. | objects | select(.type == "workspace")
          | select(any(.. | objects; .window? == $w)) | .name) // empty')
fi

case "$event" in
  Stop)         title="Claude is done" ; body="${project}" ;;
  Notification) title="Claude needs your input" ; body="${project} · ${msg}" ;;
  *)            title="Claude Code" ; body="${project}" ;;
esac
[ -n "$ws" ] && body="${body}\nworkspace ${ws}"

# notify-send -A attend le clic : on détache pour ne pas bloquer Claude
setsid -f bash -c '
  action=$(notify-send -a "Claude Code" -i "$4" -A default="Go to window" "$1" "$(printf "%b" "$2")")
  if [ "$action" = default ] && [ -n "$3" ]; then
    i3-msg "[id=$3] focus" >/dev/null
  fi
' _ "$title" "$body" "$win" "$HOME/.config/script/icons/claude.svg" >/dev/null 2>&1 </dev/null

exit 0
