#!/bin/bash
# Copy the simulation sources into the work directory ($RACK_WORK/src, default ~/rack/src) without CR characters.
S="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
W=${RACK_WORK:-$HOME/rack}
mkdir -p "$W/src/src/rackFan/Make"
cd "$S" || exit 1
for f in *.py run_cases.sh src/rackFan/rackFan.C src/rackFan/Make/files src/rackFan/Make/options; do
    tr -d '\r' < "$f" > "$W/src/$f"
done
