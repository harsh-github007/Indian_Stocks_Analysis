w=${NSE_WORK:-$(dirname "$0")/../../work}/rounding_retest/mto; mkdir -p "$w"
d=$1; f=$(echo "$d" | awk -F- '{print $3 $2 $1}'); o=$w/$d.dat
[ -s "$o" ] && exit 0
for i in 1 2 3; do curl -s -f -A "Mozilla/5.0" -o "$o" "https://nsearchives.nseindia.com/archives/equities/mto/MTO_$f.DAT" && exit 0; sleep 2; done
echo fail $d
