#!/usr/bin/env bash
# Print the local path of the Depot world, downloading the model on the first run.
set -euo pipefail

sim_package="$(ros2 pkg prefix --share nav2_minimal_tb4_sim)"
cache="${XDG_CACHE_HOME:-$HOME/.cache}/m3pro-depot"
mkdir -p "$cache"
scratch="$(mktemp -d "$cache/.prepare.XXXXXX")"
trap 'rm -rf -- "$scratch"' EXIT

if [[ ! -f "$cache/Depot/model.sdf" ]]; then
    url='https://fuel.gazebosim.org/1.0/openrobotics/models/depot/tip/depot.zip'
    curl --fail --location --retry 2 --output "$scratch/depot.zip" "$url"
    unzip -q "$scratch/depot.zip" -d "$scratch/Depot"
    test -f "$scratch/Depot/model.config"
    test -f "$scratch/Depot/model.sdf"
    mv -T -- "$scratch/Depot" "$cache/Depot"
fi

ros2 run xacro xacro "$sim_package/worlds/depot.sdf" headless:=false -o "$scratch/depot.sdf"
python3 - "$scratch/depot.sdf" "$cache/Depot" <<'PY'
from pathlib import Path
import sys

world, model = (Path(arg) for arg in sys.argv[1:])
upstream_uri = "https://fuel.gazebosim.org/1.0/OpenRobotics/models/Depot"
sdf = world.read_text()
if upstream_uri not in sdf:
    raise SystemExit("Could not find the Depot model URI in the installed Nav2 world.")
world.write_text(sdf.replace(upstream_uri, model.resolve().as_uri()))
PY
mv -- "$scratch/depot.sdf" "$cache/depot.sdf"
printf '%s\n' "$cache/depot.sdf"
