#!/usr/bin/env bash
set -e

source /opt/ros/jazzy/setup.bash
source /opt/m3pro_ws/install/local_setup.bash
exec "$@"
