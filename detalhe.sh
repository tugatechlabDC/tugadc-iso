free -m | head -3; df -m / | tail -1; du -xm /run/live/overlay/rw | sort -rn | awk '$1>=15' | head -14
for p in /proc/[0-9]*; do r=$(awk '/^Pss:/{a=$2}/^Pss_Anon/{b=$2}END{print int(a/1024)+0, int(b/1024)+0}' $p/smaps_rollup 2>/dev/null) || continue; set -- $r; [ "${1:-0}" -ge 8 ] && echo "$1 anon=$2 $(tr '\0' ' ' < $p/cmdline | cut -c1-90)"; done | sort -rn
systemctl list-timers --no-pager --no-legend | cut -c1-150; systemctl status cups --no-pager | head -4
grep -E "AnonPages|AnonHuge" /proc/meminfo; for p in plasmashell kwin_wayland; do grep AnonHuge /proc/$(pgrep -o $p)/smaps_rollup; done
