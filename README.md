Steps to install zerorpc on the Raspberry Pi
For node:
1) wget http://download.zeromq.org/zeromq-4.0.1.tar.gz # or 3.2.3
2) tar xzvf zeromq-4.0.1.tar.gz
3) cd zeromq-4.0.1/
4) ./configure
5) make
6) sudo make install
7) export LD_LIBRARY_PATH=/usr/local/lib
8) npm install zmq
9) npm install zerorpc

For python:
1) sudo apt-get install libevent-dev
2) sudo pip install zerorpc