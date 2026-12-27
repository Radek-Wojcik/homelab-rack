#!/bin/bash
# bash run_round2.sh "<layout:variant:h:suffix> ..." [iterations] [parallel]
# Build the fan library first with ../run.sh.
TASKS=$1; IT=${2:-2000}; JOBS=${3:-16}
S="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
W=${RACK_WORK:-$HOME/rack}/round2; SRC=$W/src
mkdir -p $SRC $W/cases
for f in "$S"/rackcfd.py "$S"/post.py "$S"/layout_a.py "$S"/layout_b.py "$S"/round2/round2_a.py "$S"/round2/round2_b.py; do
    tr -d '\r' < "$f" > "$SRC/$(basename "$f")"
done
source /usr/lib/openfoam/openfoam2606/etc/bashrc
[ -f "$FOAM_USER_LIBBIN/librackFan.so" ] || { echo "librackFan is missing (build it with ../run.sh)"; exit 1; }
solve() {
    IFS=: read -r u v h suf <<< "$1"
    local c=$W/cases/$v$suf
    rm -rf "$c"
    (
        set -e
        python3 $SRC/rackcfd.py $u $v $c case $h $IT 1
        cd $c
        blockMesh > log.blockMesh 2>&1
        python3 $SRC/rackcfd.py $u $v $c fluid
        subsetMesh fluid -patch walls -overwrite > log.subsetMesh 2>&1
        python3 $SRC/rackcfd.py $u $v $c zones
        buoyantBoussinesqSimpleFoam > log.solver 2>&1
        postProcess -func writeCellCentres -latestTime > log.centres 2>&1
    ) && echo "OK     $v$suf $(date +%T)" || echo "FAILED $v$suf (see $c)"
}
for z in $TASKS; do
    while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do wait -n; done
    solve $z &
done
wait
echo DONE
