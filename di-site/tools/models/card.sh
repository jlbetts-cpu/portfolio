#!/bin/sh
# ./card.sh <name> <world> <folder> <wide> <high>   one card, start to finish
cd "$(dirname "$0")" && python3 cards.py "$1" "$3/rawcard-$1.png" "$4" "$5" 2>&1 | grep -E " s$|Error" ; cd ../paint && python3 card.py "$3/rawcard-$1.png" "$2" "$3/card-$1.png"
