#!/bin/bash
# Solve variants:  bash run_cases.sh <layout> "<variant ...>" [h] [iterations] [cores] [parallel] [suffix]
# Sources are taken from the work directory prepared by sync.sh.
LAYOUT=$1; VARIANTS=$2; H=${3:-10}; IT=${4:-2500}; NP=${5:-1}; JOBS=${6:-16}; SUF=${7:-}
source /usr/lib/openfoam/openfoam2606/etc/bashrc
export OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1
W=${RACK_WORK:-$HOME/rack}
SRC=$W/src
[ -f "$FOAM_USER_LIBBIN/librackFan.so" ] || (cd $SRC/src/rackFan && wmake libso > $W/wmake.log 2>&1) || { tail -30 $W/wmake.log; exit 1; }

solve() {
    local v=$1 c=$W/cases/$1$SUF
    rm -rf "$c"
    (
        set -e
        python3 $SRC/rackcfd.py $LAYOUT $v $c case $H $IT $NP
        cd $c
        blockMesh > log.blockMesh 2>&1
        python3 $SRC/rackcfd.py $LAYOUT $v $c fluid
        subsetMesh fluid -patch walls -overwrite > log.subsetMesh 2>&1
        python3 $SRC/rackcfd.py $LAYOUT $v $c zones
        checkMesh > log.checkMesh 2>&1
        if [ "$NP" -gt 1 ]; then
            decomposePar > log.decomposePar 2>&1
            mpirun -np $NP --bind-to none buoyantBoussinesqSimpleFoam -parallel > log.solver 2>&1
            reconstructPar -latestTime > log.reconstructPar 2>&1
        else
            # one core per case: much faster than MPI on a loaded machine
            buoyantBoussinesqSimpleFoam > log.solver 2>&1
        fi
        postProcess -func writeCellCentres -latestTime > log.centres 2>&1
        rm -rf processor*
    ) && echo "OK     $v$SUF $(date +%T)" || echo "FAILED $v$SUF (see $c)"
}

for v in $VARIANTS; do
    while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do wait -n; done
    solve $v &
done
wait
echo DONE
