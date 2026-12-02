#!/usr/bin/env bash
# État réseau pour le module polybar custom/network :
#   câble ethernet connecté → icône ethernet
#   sinon wifi connecté     → icône wifi selon la force du signal
#   sinon                   → icône « pas de réseau » (rouge)
. "$HOME/.config/theme/colors.sh"  # palette du rice

states=$(nmcli -t -f TYPE,STATE device 2>/dev/null)

if grep -q '^ethernet:connected$' <<<"$states"; then
  echo "󰈀"
elif grep -q '^wifi:connected$' <<<"$states"; then
  signal=$(nmcli -t -f IN-USE,SIGNAL device wifi list --rescan no 2>/dev/null | awk -F: '$1=="*"{print $2; exit}')
  signal=${signal:-0}
  if   [ "$signal" -ge 80 ]; then echo "󰤨"
  elif [ "$signal" -ge 60 ]; then echo "󰤥"
  elif [ "$signal" -ge 40 ]; then echo "󰤢"
  elif [ "$signal" -ge 20 ]; then echo "󰤟"
  else                            echo "󰤯"
  fi
else
  echo "%{F$THEME_ALERT}󰤮%{F-}"
fi
