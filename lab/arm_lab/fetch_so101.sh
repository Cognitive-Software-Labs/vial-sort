#!/usr/bin/env bash
# ============================================================================
#  Fetch the SO-101 arm's 3D model (URDF and meshes), which lab/arm_lab draws
#  and lab/quest uses for its inverse kinematics.
#      bash lab/arm_lab/fetch_so101.sh          # -> lab/arm_lab/SO101/ (kept out of Git)
#      bash lab/arm_lab/fetch_so101.sh <dir>    # somewhere else
#
#  It is the folder Simulation/SO101 of the public repository
#  https://github.com/TheRobotStudio/SO-ARM100 (Apache-2.0) at commit aec17bbc
#  of 2025-11-27, the folder as it stood when the workstation's ~/lerobot/SO101
#  was copied on 2026-06-08. The URDF and the 13 meshes the code uses are the
#  same bytes as that copy; the check below compares their SHA-256. They are
#  the same in every commit of that repository from 385e8d7c (2025-07-02) to
#  141aea7b (2026-11-20).
#  Needs git (2.25 or newer) and the network; the folder is 16 MB.
# ============================================================================
set -euo pipefail
COMMIT=aec17bbc256d1a7342d53aaa4950595d4c30b40d
DEST="${1:-$(cd "$(dirname "$0")" && pwd)/SO101}"
if [ -e "$DEST" ]; then
  echo "$DEST exists -- remove it first to fetch it again"; exit 1
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
git -C "$TMP" init -q
git -C "$TMP" remote add origin https://github.com/TheRobotStudio/SO-ARM100
git -C "$TMP" sparse-checkout set --no-cone /Simulation/SO101/
git -C "$TMP" fetch -q --depth 1 --filter=blob:none origin "$COMMIT"
git -C "$TMP" -c advice.detachedHead=false checkout -q FETCH_HEAD

(cd "$TMP/Simulation/SO101" && sha256sum -c --quiet) <<'EOF'
3a65d2d35e68a8d2f0c2cc176d19b884506543c93ba72980145b80abe276022c  so101_new_calib.urdf
8cd2f241037ea377af1191fffe0dd9d9006beea6dcc48543660ed41647072424  assets/base_motor_holder_so101_v1.stl
bb12b7026575e1f70ccc7240051f9d943553bf34e5128537de6cd86fae33924d  assets/base_so101_v2.stl
31242ae6fb59d8b15c66617b88ad8e9bded62d57c35d11c0c43a70d2f4caa95b  assets/motor_holder_so101_base_v1.stl
887f92e6013cb64ea3a1ab8675e92da1e0beacfd5e001f972523540545e08011  assets/motor_holder_so101_wrist_v1.stl
785a9dded2f474bc1d869e0d3dae398a3dcd9c0c345640040472210d2861fa9d  assets/moving_jaw_so101_v1.stl
9be900cc2a2bf718102841ef82ef8d2873842427648092c8ed2ca1e2ef4ffa34  assets/rotation_pitch_so101_v1.stl
75ef3781b752e4065891aea855e34dc161a38a549549cd0970cedd07eae6f887  assets/sts3215_03a_no_horn_v1.stl
a37c871fb502483ab96c256baf457d36f2e97afc9205313d9c5ab275ef941cd0  assets/sts3215_03a_v1.stl
d01d1f2de365651dcad9d6669e94ff87ff7652b5bb2d10752a66a456a86dbc71  assets/under_arm_so101_v1.stl
475056e03a17e71919b82fd88ab9a0b898ab50164f2a7943652a6b2941bb2d4f  assets/upper_arm_so101_v1.stl
e197e24005a07d01bbc06a8c42311664eaeda415bf859f68fa247884d0f1a6e9  assets/waveshare_mounting_plate_so101_v2.stl
4b17b410a12d64ec39554abc3e8054d8a97384b2dc4a8d95a5ecb2a93670f5f4  assets/wrist_roll_follower_so101_v1.stl
6c7ec5525b4d8b9e397a30ab4bb0037156a5d5f38a4adf2c7d943d6c56eda5ae  assets/wrist_roll_pitch_so101_v2.stl
EOF

mkdir -p "$(dirname "$DEST")"
cp -r "$TMP/Simulation/SO101" "$DEST"
echo "fetched Simulation/SO101 of TheRobotStudio/SO-ARM100 at ${COMMIT:0:8} into $DEST (URDF and meshes checked)"
