#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")"
if [[ ! -r /opt/ros/noetic/setup.bash ]]; then
  echo "ROS Noetic is required. See README.md." >&2
  exit 1
fi
source /opt/ros/noetic/setup.bash
export ROS_PACKAGE_PATH="$(dirname "$PWD"):$ROS_PACKAGE_PATH"
export ROS_IP=127.0.0.1 ROS_MASTER_URI=http://127.0.0.1:11311
export DWA_RESULTS_DIR="${DWA_RESULTS_DIR:-$PWD/results}"
if grep -qi microsoft /proc/version; then
  export QT_X11_NO_MITSHM=1 LP_NUM_THREADS=2
  export LIBGL_ALWAYS_SOFTWARE=${LIBGL_ALWAYS_SOFTWARE:-1}
fi
if [[ -z "$DISPLAY" && "$*" != *rviz:=false* ]]; then
  echo "No DISPLAY. Use rviz:=false for headless mode." >&2
  exit 2
fi
if [[ ! -x scripts/lab.py ]]; then chmod +x scripts/lab.py; fi
exec roslaunch ros1_dwa demo.launch "$@"
