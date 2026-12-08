d=$1; f=$(date -d $d +%d%m%Y); o=/tmp/claude-0/rb/mto/$d.dat
[ -s $o ] && exit 0
for i in 1 2 3; do curl -s -f -A "Mozilla/5.0" -o $o "https://nsearchives.nseindia.com/archives/equities/mto/MTO_$f.DAT" && exit 0; sleep 2; done
echo fail $d
