#!/bin/bash

if [[ "$1" == "profile" ]]; then
    LD_LIBRARY_PATH=$PWD/AuroraViz/lib python -m cProfile -o testFindBeats.prof AuroraViz/FindBeatTests/testFindBeats.py
else
    LD_LIBRARY_PATH=$PWD/AuroraViz/lib python AuroraViz/FindBeatTests/testFindBeats.py
fi
