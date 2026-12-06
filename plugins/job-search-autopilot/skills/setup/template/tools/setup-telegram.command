#!/bin/bash
# Double-click on a Mac to connect Telegram notifications (Windows/Linux: run
#   python3 tools/notify.py telegram-setup   from the job-search folder in a terminal).
cd "$(dirname "$0")/.." || exit 1
python3 tools/notify.py telegram-setup || { read -r -p "Press Return to close." _; exit 1; }
echo
read -r -p "Also send queued messages automatically in the background every 10 minutes? [Y/n] " yn
case "$yn" in
  [Nn]*) echo "Skipped. You can run: python3 tools/notify.py install-agent" ;;
  *) python3 tools/notify.py install-agent ;;
esac
echo
read -r -p "All set. Press Return to close." _
