#!/bin/bash
# SPDX-License-Identifier: GPL-2.0-or-later
# run-all.sh: every row of rows.tsv, headless, then RESULTS.md.
# GeoClue rows run GeoClue alone in a container with no network; widget rows run a real Plasma login in a container,
# once with the author's release (AUTHOR_TREE) and once with the edition's fork (the image's package).
# Env:
#   RIG          the stereo-proof-rig scripts folder of a Sparky-OS/sparky-stereo-os checkout (weather-location, login-splash)
#   IMAGE        the rig image (login-splash/mkrig.sh with the packages README.md names)
#   AUTHOR_TREE  a checkout of the author's release tag, for the "author" widget rows
#   OUT          results folder (default ./results); ONLY a regular expression of row ids (default every row)
#   CARD         amd (default) or nvidia or none: KWin's render node for the widget rows' captures
#   DOCKER_HOST, ROWS_UTC, CONTAINER_IDS, NAME_PREFIX as the rig's case scripts take them
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
: "${RIG:?the stereo-proof-rig scripts folder}" "${IMAGE:?the rig image}"
WL=$RIG/weather-location
OUT=$(mkdir -p "${OUT:-$PWD/results}" && cd "${OUT:-$PWD/results}" && pwd)
ONLY=${ONLY:-.}
EMPTY=$OUT/.empty; mkdir -p "$EMPTY"
export NAME_PREFIX=${NAME_PREFIX:-aww-location}
seed() {
	local w=$1
	[ -d "$OUT/seed-$w/login/home" ] && return 0
	CARD=${CARD:-amd} RECORDINGS=$EMPTY CASE_TIMEOUT=150 RUN_MOUNTS="${AUTHOR_TREE:-$EMPTY}:/aww:ro" \
		bash "$WL/case.sh" "$IMAGE" "$OUT/seed-$w" PROBE=/rig/aww-probe.sh STEP=awwsetup WIDGET="$w" WIDGET_DIR=/aww \
		USER_SETUP=/rig/aww-user-setup.sh GEO_SOURCES=none BBC=none
}
while IFS=$'\t' read -r id kind widget _lat _lon _tol _expect _what vars; do
	case "$id" in ''|'#'*) continue ;; esac
	[[ "$id" =~ $ONLY ]] || continue
	read -r -a kv <<< "$vars"
	timeout_s=300
	for v in "${kv[@]}"; do case "$v" in CASE_TIMEOUT=*) timeout_s=${v#CASE_TIMEOUT=} ;; esac; done
	if [ "$kind" = geoclue ]; then
		echo "row $id"
		CASE_TIMEOUT=$timeout_s bash "$WL/geoclue-case.sh" "$IMAGE" "$OUT/$id" "${kv[@]}" || echo "row $id: exit $?"
		continue
	fi
	widgets=$widget; [ "$widget" = both ] && widgets="author fork"
	for w in $widgets; do
		[ "$w" = author ] && [ -z "${AUTHOR_TREE:-}" ] && { echo "row $id-$w: AUTHOR_TREE not set, skipped"; continue; }
		seed "$w"
		echo "row $id-$w"
		CARD=${CARD:-amd} RECORDINGS=$EMPTY CASE_TIMEOUT=$timeout_s \
			RUN_MOUNTS="${AUTHOR_TREE:-$EMPTY}:/aww:ro $OUT/seed-$w/login/home:/seed:ro" \
			bash "$WL/case.sh" "$IMAGE" "$OUT/$id-$w" PROBE=/rig/aww-probe.sh STEP=awwrow WIDGET="$w" WIDGET_DIR=/aww \
			USER_SETUP=/rig/aww-user-setup.sh CONFIG_SEED=/seed BBC=none "${kv[@]}" || echo "row $id-$w: exit $?"
	done
done < "$HERE/rows.tsv"
python3 -I "$HERE/results.py" "$HERE/rows.tsv" "$OUT" > "$OUT/RESULTS.md"
echo "$OUT/RESULTS.md"
