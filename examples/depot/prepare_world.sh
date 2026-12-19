#!/usr/bin/env bash
# Compatibility entry point for the installed Depot preparation command.
set -euo pipefail
exec ros2 run m3pro_gazebo prepare_depot_world "$@"
