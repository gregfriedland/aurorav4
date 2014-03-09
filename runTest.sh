#!/bin/bash

if [[ `uname` == "Darwin" ]]; then
    export DYLD_LIBRARY_PATH=./AuroraViz/lib
else
    export LD_LIBRARY_PATH=./AuroraViz/lib
fi

if [[ "$1" == "profile" ]]; then
    python -m cProfile -o testFindBeats.prof AuroraViz/FindBeatTests/testFindBeats.py
else
    python AuroraViz/FindBeatTests/testFindBeats.py
fi
