#!/bin/sh
# Runs when a notification is clicked: focus.sh <herdr binary> <socket> <pane id>
HERDR_SOCKET_PATH="$2" "$1" agent focus "$3"
exec /usr/bin/open -b com.googlecode.iterm2
