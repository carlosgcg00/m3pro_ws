#!/usr/bin/env bash
# Run with the M3 Pro at its initial pose in the Depot simulation.
set -eo pipefail

assets="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cube=pickup_cube
mode="${1:-}"
if [[ $# -gt 1 || ( -n "$mode" && "$mode" != --fast ) ]]; then
    printf 'Usage: bash %s [--fast]\n' "$0" >&2
    exit 2
fi

move_arm() {
    local output
    output="$(timeout 40s ros2 action send_goal \
        /arm_controller/follow_joint_trajectory \
        control_msgs/action/FollowJointTrajectory \
        "{trajectory: {joint_names: [arm1_Joint, arm2_Joint, arm3_Joint, arm4_Joiint, arm5_Joint], points: [$1]}}")"
    if ! [[ "$output" == *"Goal finished with status: SUCCEEDED"* ]]; then
        printf '%s\n' "$output" >&2
        return 1
    fi
}

move_pair() {
    local first="{positions: [$1], time_from_start: {sec: 4}}"
    local second="{positions: [$2], time_from_start: {sec: 4}}"
    if [[ "$mode" == --fast ]]; then
        move_arm "{positions: [$1], time_from_start: {sec: 2}}, {positions: [$2], time_from_start: {sec: 3}}"
    else
        move_arm "$first"
        move_arm "$second"
    fi
}

spawn() {
    local output
    output="$(timeout 15s ros2 run ros_gz_sim create -world depot \
        -file "$assets/$1.sdf" -name "$2" -x 0.21 -y 0 -z "$3" 2>&1)"
    if ! [[ "$output" == *"Entity creation successful"* ]]; then
        printf '%s\n' "$output" >&2
        return 1
    fi
}

cube_height() {
    timeout 8s gz model -m "$cube" --pose | awk '/Pose \[ XYZ/{getline; print $3+0; exit}'
}

controllers="$(timeout 12s ros2 control list_controllers)" || {
    printf 'Could not find the M3 Pro controller manager. Start Depot and source the same ROS environment in both terminals.\n' >&2
    exit 1
}
for controller in arm_controller gripper_controller; do
    if ! awk -v name="$controller" '$1 == name && $NF == "active" { found = 1 } END { exit !found }' <<<"$controllers"; then
        printf 'Controller %s is inactive.\n' "$controller" >&2
        printf 'Activate the controllers before retrying:\n' >&2
        printf '  ros2 run controller_manager spawner joint_state_broadcaster arm_controller gripper_controller --switch-timeout 20\n' >&2
        exit 1
    fi
done

models="$(timeout 8s gz model --list)"
if ! grep -Fq 'Requesting state for world [depot]' <<<"$models"; then
    printf 'Could not find the Depot world in Gazebo.\n' >&2
    exit 1
fi
if ! grep -Fxq '    - pickup_stand' <<<"$models"; then
    spawn stand pickup_stand 0.11
fi
if ! grep -Fxq "    - $cube" <<<"$models"; then
    spawn cube "$cube" 0.241
fi

printf 'Opening the gripper and approaching the stand.\n'
timeout 32s ros2 run m3pro_gazebo manipulate open
move_pair '0.00008, -0.45987, -0.40212, -0.81058, -1.46901' \
          '0.00007, -0.44185, -0.48729, -0.89741, -1.31504'
before="$(cube_height)"

printf 'Closing the gripper.\n'
if close_output="$(timeout 30s ros2 run m3pro_gazebo manipulate close 2>&1)"; then
    printf '%s\n' "$close_output"
elif [[ "$close_output" == *'goal_time_tolerance'* ]]; then
    printf 'The gripper did not reach its closed position. Checking whether the cube lifts.\n'
else
    printf '%s\n' "$close_output" >&2
    exit 1
fi

printf 'Lifting the arm.\n'
move_pair '0.00009, -0.40812, -0.30744, -0.86861, -1.55741' \
          '0.00009, -0.49891, 0.00112, -1.07289, -1.5708'
after="$(cube_height)"

awk -v before="$before" -v after="$after" 'BEGIN {
    if (before == "" || after == "") {
        print "Could not measure the cube height." > "/dev/stderr"
        exit 1
    }
    printf "Cube height: %.3f m before, %.3f m after.\n", before, after
    if (after - before >= 0.01) {
        print "Cube lifted."
        exit 0
    }
    print "The cube did not lift." > "/dev/stderr"
    exit 1
}'
