#!/bin/bash

gcc -c cfftpack.c -fPIC
gcc -shared -o libcfftpack.so cfftpack.o
