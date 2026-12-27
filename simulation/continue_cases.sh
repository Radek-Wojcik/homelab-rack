#!/bin/bash
# Run more iterations from the last save:  bash continue_cases.sh <end> <averaging_start> <case...>
source /usr/lib/openfoam/openfoam2606/etc/bashrc
W=${RACK_WORK:-$HOME/rack}
END=$1; FROM=$2; shift 2
for v in "$@"; do
    (
        cd "$W/cases/$v" || exit 1
        sed -i "s/endTime [0-9]*;/endTime $END;/; s/writeInterval [0-9]*; purgeWrite/writeInterval $END; purgeWrite/; s/timeStart [0-9]*;/timeStart $FROM; restartOnRestart true;/" system/controlDict
        buoyantBoussinesqSimpleFoam > log.solver2 2>&1 && postProcess -func writeCellCentres -latestTime > log.centres 2>&1 \
            && echo "OK     $v $(date +%T)" || echo "FAILED $v"
    ) &
done
wait
echo DONE
