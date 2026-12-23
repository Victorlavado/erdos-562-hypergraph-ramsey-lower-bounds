# both.sh NAME N : copies search/found/NAME.* to cert/ (never overwrites), then runs both checkers on the copy
cd "$(dirname "$0")/.."; for e in csv spec model; do cp -n "search/found/$1.$e" cert/; done
[ -x check/chk.exe ] || (cd check && go build -o chk.exe main.go); h=$(sha256sum "cert/$1.csv"); echo "$h"
(timeout 900 check/chk.exe "cert/$1.csv" $2) & (timeout 1500 python check/check_numpy.py "cert/$1.csv" $2 | grep -v '  flip') & wait
[ "$h" = "$(sha256sum "cert/$1.csv")" ] && echo "file unchanged during check"
