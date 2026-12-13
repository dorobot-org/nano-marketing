#!/bin/bash
# Run one Blender operation in the local production folder.
set -euo pipefail
cd "$(dirname "$0")/.."
op="${1:-}"
episode="${2:-}"
if [[ ! "$episode" =~ ^[1-5]$ ]];then
  printf '%s\n' 'Use production/stage.sh {build|render|cover|pack|check|check-mix} EPISODE [extra flags]' >&2
  exit 2
fi
shift 2
export PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
export BLENDER_USER_CONFIG="$PWD/.work/config" BLENDER_USER_SCRIPTS="$PWD/.work/scripts"
mkdir -p .work/config .work/scripts .work/logs .work/proof .work/frames scenes scores masters
if [[ -z "${BLENDER:-}" ]];then
  for b in "$PWD/.work/tools/Blender.app/Contents/MacOS/Blender" /Applications/Blender.app/Contents/MacOS/Blender "$(command -v blender || true)";do
     if [[ -x "$b" ]];then BLENDER="$b";break;fi
  done
fi
if [[ -z "${BLENDER:-}" || ! -x "$BLENDER" ]];then
    echo 'Set BLENDER to the path of the Blender executable.' >&2
    exit 1
fi
input=(scenes/0"$episode"-*.blend)
if [[ "$op" == check-mix ]];then input=(.work/delivery/scenes/0"$episode"-*.blend);fi
if [[ "$op" != build && ( "${#input[@]}" != 1 || ! -f "${input[0]}" ) ]];then
   echo "Expected one .blend for episode $episode" >&2
   exit 1
fi
log=".work/logs/$op$episode.log"
case "$op" in
 build) input=(); file=build; flags=("$episode") ;;
 render) file=render; flags=() ;;
 cover) file=poster_camera; flags=(--out .work/proof/hero --percent 140 --which -2 --samples 128) ;;
 pack) file=package_scene; flags=() ;;
 check) file=package_scene; flags=(--check) ;;
 check-mix) file=package_scene; flags=(--check --mixdown) ;;
 *) echo "Unknown operation $op" >&2;exit 2 ;;
esac
echo "$op episode $episode. Log in $log"
# Hide the kernel update chatter from the terminal and keep a progress record.
if ! "$BLENDER" -b --factory-startup ${input[@]+"${input[@]}"} --python-exit-code 1 --python "production/$file.py" -- ${flags[@]+"${flags[@]}"} "$@" 2>&1 | awk '!/^Fra:|^\./||/Finished|Error|Warning/{print; fflush()}' >"$log";then
   tail -30 "$log"
   exit 1
fi
tail -8 "$log"
