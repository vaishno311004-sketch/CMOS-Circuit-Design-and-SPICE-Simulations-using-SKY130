#!/usr/bin/env bash
# Re-run each sizing case from the upstream workshop's design directory.
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
DESIGN="$(cd "${1:?Usage: bash Day3/run_sizing.sh /path/to/workshop/design}" && pwd)"
OUT="$(mktemp -d "$HERE/reproduced.XXXXXXXX")"
mkdir -p "$OUT/graphs" "$OUT/reports"
cd "$DESIGN"
for tag in 036 072 084 090 099 108 144 180; do
    file="$HERE/netlists/day3_sizing_Wp${tag}.spice"
    tmp="$(mktemp "$DESIGN/day3_reproduction_XXXXXX.spice")"
    sed "s|/home/vidyashree/CMOS_Workshop/Day3/graphs/|$OUT/graphs/|g" "$file" > "$tmp"
    if ngspice -b "$tmp" > "$OUT/reports/Wp${tag}.log" 2>&1; then
        echo "Wp${tag} completed"
    else
        echo "Wp${tag} failed; see its log"
    fi
    rm -f "$tmp"
    grep -Ei '^(vm|tphl|tplh)[[:space:]]*=' "$OUT/reports/Wp${tag}.log" || true
done
printf 'Reproduction outputs: %s\n' "$OUT"
