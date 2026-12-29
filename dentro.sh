p=$(pgrep -o plasmashell); set -- $(awk '/^Pss:/{a=$2}/^Pss_Anon/{b=$2}END{print int(a/1024),int(b/1024)}' /proc/$p/smaps_rollup); c=$(cut -d' ' -f14,15 /proc/$p/stat | tr ' ' +); k=$(pgrep -o kwin_wayland); kc=$(cut -d' ' -f14,15 /proc/$k/stat | tr ' ' +)
echo "R $(ps -o etimes= -p $p)s plasmashell=$1 anon=$2 cpu=$((c))t kwin=$((kc))t usado=$(free -m | awk '/^Mem/{print $3}')"
