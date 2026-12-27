#!/bin/sh
# ./place.sh <layer> <hour> <folder> <wide> <high> [brush size]   one layer of a place: built and lit in Blender, then painted with his brush
cd "$(dirname "$0")" && python3 place.py "$1" "$2" "$3/raw-$1-$2.png" "$4" "$5" 2>&1 | grep -E " s$|Error|error" ; cd ../paint && python3 hand.py "$3/raw-$1-$2.png" "$3/$1-$2.png" "${6:-.42}" && echo "$1 $2 painted"
