Hardware components

* Beagle Bone Black
* Teensy 3.0
* 576 [WS2801 LEDs](http://www.aliexpress.com/store/product/addressable-WS2801-DC5V-36pixels-with-36ledss-m-led-digital-strip-non-waterproof-5m-long/701799_1309083264.html) arranged as 18 x 1m strips; nonwaterproof with 3M adhesive tape on the back
* [5V 200W powersupply](http://www.aliexpress.com/store/product/200W-Dual-Output-Switching-Power-Supply-88-264VAC-input-5V-200W-output-CE-and-ROHS-approved/701799_289599892.html)
* [TP-LINK TL-WN721N](http://www.amazon.com/TP-LINK-TL-WN721N-Wireless-Adapter-150Mbps/dp/B002ZDQHS4/ref=pd_sim_e_1) (uses Atheros chipset which is well supported)
* Powered (required?) USB hub (e.g. [Belkin Ultra-Slim](http://www.amazon.com/gp/product/B005A0B3FG/ref=wms_ohs_product?ie=UTF8&psc=1) or [Gear Head](http://www.amazon.com/Gear-Head-4-Port-Powered-UH5500ESP/dp/B004OBZ088/ref=sr_1_6?s=electronics&ie=UTF8&qid=1384228921&sr=1-6&keywords=powered+USB+hub))
* [Surge protector](http://www.amazon.com/gp/product/B0000AI0N1/ref=oh_details_o03_s00_i00?ie=UTF8&psc=1)  

Woodworking components

* White LT40 translucent acrylic from TAP plastics (to diffuse the LEDs)
* Silicone adhesive (like [this one](http://www.amazon.com/gp/product/B0002UEPVI/ref=noref?ie=UTF8&psc=1&s=automotive)) to glue the strips onto board
* 1/2" plywood board (to glue the LEDs to)
* Walnut-veneered 3/4" pylwood (for the frame)
* 24" long 4x4 (to help with mounting)
* [Hangman flush-to-wall hanger](http://www.amazon.com/Hangman-Heavy-Duty-Mirror-Picture-Hanger/dp/B000IU12J0/ref=sr_1_2?ie=UTF8&qid=1384233519&sr=8-2&keywords=hangman+hanger)

 
  
  
Beagle Bone Black setup

* [Install Ubuntu](http://shrkey.com/setting-up-beaglebone-black-to-boot-off-the-microsd-card/) (not required but made my life easier)
* Install ZeroMQ:
  1.  wget http://download.zeromq.org/zeromq-4.0.1.tar.gz # or 3.2.3
  2.  tar xzvf zeromq-4.0.1.tar.gz
  3. cd zeromq-4.0.1/
  4. ./configure
  5. make
  6. sudo make install
  7. export LD_LIBRARY_PATH=/usr/local/lib

* Install Node.js (no recent package exists for BBB so must be built from source)

  1. wget http://nodejs.org/dist/v0.10.21/node-v0.10.21.tar.gz
  2. tar zxvf node-v0.10.21.tar.gz
  3. cd node-v0.10.21
  4. ./configure --without-snapshot && make && sudo make install 

* Install node ZMQ bindings
  1. npm install zmq


* Install Python ZMQ bindings: (pip doesn't work)
  1. wget https://pypi.python.org/packages/source/C/Cython/Cython-0.19.2.tar.gz
  2. tar xzvf Cython-0.19.2
  3. cd Cython-0.19.2
  4. sudo python setup.py install
  5. wget https://pypi.python.org/packages/source/p/pyzmq/pyzmq-14.0.0.tar.gz
  6. tar xzvf pyzmq-14.0.0
  7. cd pyzmq-14.0.0
  8. sudo python setup.py install