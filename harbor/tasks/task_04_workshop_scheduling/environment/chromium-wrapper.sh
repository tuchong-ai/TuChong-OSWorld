#!/bin/bash
# Browser launcher for tasks 03/04.  Harbor starts Chromium with about:blank;
# open the task application instead, remove the remote-debugging listener (the
# GUI harness uses screenshots and xdotool, not CDP), and enter the restricted
# Landlock profile before exec'ing Chromium.
set -euo pipefail
args=("$@")
out=()
for ((i = 0; i < ${#args[@]}; i++)); do
  a="${args[$i]}"
  case "$a" in
    about:blank)
      out+=("http://127.0.0.1:8000/")
      ;;
    --remote-debugging-port=*)
      ;;
    *)
      out+=("$a")
      ;;
  esac
done
if [ ${#out[@]} -eq 0 ]; then
  out=("http://127.0.0.1:8000/")
fi
exec /usr/local/libexec/desktop_guard.py chromium "${out[@]}"
