#!/bin/bash

if [[ `uname` == "Darwin" ]]; then
  export CFLAGS="-arch i386 -arch x86_64"
fi

gcc -O3 -c cfftpack.c -fPIC $CFLAGS
gcc -shared -o libcfftpack.so cfftpack.o $CFLAGS
