#!/bin/bash

gcc -O3 -c cfftpack.c -fPIC
gcc -shared -o libcfftpack.so cfftpack.o
