#!/bin/bash
# Double-click on a Mac to connect Telegram notifications (Windows/Linux: run
#   python3 tools/notify.py telegram-setup   from the job-search folder in a terminal).
cd "$(dirname "$0")/.." || exit 1
python3 tools/notify.py telegram-setup || { read -r -p "Press Return to close." _; exit 1; }
echo
echo "Optional: a small background job on this Mac that sends queued Telegram messages every 10 minutes."
echo "It is the only thing the plugin installs outside your job-search folder; remove it with"
echo "  python3 tools/notify.py uninstall-agent"
read -r -p "Add it? [y/N] " yn
case "$yn" in
  [Yy]*) python3 tools/notify.py install-agent --yes ;;
  *) echo "Not added. Queued messages go out on the next run, or with: python3 tools/notify.py flush" ;;
esac
echo
read -r -p "All set. Press Return to close." _
