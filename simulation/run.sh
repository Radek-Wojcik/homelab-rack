#!/bin/bash
# bash run.sh "<variants>" [run_cases.sh arguments: h iterations cores parallel suffix]
# LAYOUT selects the layout module (default layout_a).
V=$1; shift
bash "$(dirname "$0")/sync.sh" && cd "${RACK_WORK:-$HOME/rack}/src" && bash run_cases.sh "${LAYOUT:-layout_a}" "$V" "$@"
