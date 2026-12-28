#!/bin/bash
INPUT=$(basename -- "$1")
INPUT_NO_EXTENSION="${INPUT%.*}"
OUTPUT=$INPUT_NO_EXTENSION.gif
# echo $INPUT
# echo $OUTPUT
ffmpeg -r 15 -i $INPUT -vf "split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse" -loop 2 $OUTPUT
