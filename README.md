### A new Aurora LED wall

[pic of turned on LED wall showing wood grain (animated gif?)]

##### The idea
If you'll recall, my original motivation for building the Aurora LED wall was to fill an empty wall in my apartment. Well, I recently moved into a new place which just doesn't have the space for that behemoth (8ft wide x 4ft high). Also, since the new place is much nicer than the last, I wanted something polished, something that would look "finished." So I decided to build a new and improved version of the Aurora LED wall for my new space, something I could hopefully leave on the wall for a very long time. (And it turned out to be more affordable as well).

##### The case design
After a long process of learning how to work with wood (thanks to my carpenter friend Daniel), a new Aurora LED Wall was born. This new wall was made out of stained veneered Walnut with a translucent acrylic panel so that no bolts or seams are visible, only wood grain and trippy patterns. :) The acrylic panel combined with the LEDs turned out to make the colors really pop; even more than before. It's even mounted on the wall with no visible hangers; the only thing visible other than the wood and acrylic is the power cord.

[pics of turned off led wall from different angles]

##### The hardware design
The visualization software runs on of a BeagleBone Black (an ARM microcomputer similar to the Raspberry Pi) which communicates with a Teensy 3.0 (a 32-bit microcontroller similar to an Arduino) to push bits to the LED pixels. It takes the wall about 30s to go from full off to LED bliss, making it easy and no-hassle to turn on, which is a nice convenience (the first LED wall connected to a computer which took a good 5 minutes to set up).

##### The software design

[architecture drawing]

The software architecture consists of 4 layers: a C program running on the Teensy which sends data to the LEDs, a python program running on the BeagleBone which creates the patterns, a Node.js web server running on the BeagleBone, and a javascript web app running on any HTML5-supported device used to customize the patterns and colors. In the future, I'm thinking of adding a mode to upload new visualization code directly from the web app, so anybody watching can create their own dynamic patterns.

##### The result
In the humble opinion of it's creator (just a bit biased :)), the new wall turned out better than I'd hoped. A sleek finished look, beautiful colors, dynamic and organic patterns, quick to turn on, controllable from any device, pretty affordable, and it just looks good on the wall.



## Detailed design information
The first version had a design with pixels separated by about 2", and used a computer that talked to a microcontroller which pushed bits to the LED pixels. It used 4 acrylic sheets for diffusion that were attached at the corners by bolts and separated from the LEDs by 5" using conduit pipe.

One downside of this design was that the computer had to be turned on and plugged in every time someone wanted to use the LED wall, something that was just inconvenient enough to be a barrier to using it often.

Another downside, was that there was a lot of clutter with all the bolts keeping the diffusing panels in place, and with the power supply prominently placed in the front.


##### Hardware components

* Beagle Bone Black
* Teensy 3.0
* 576 [WS2801 LEDs](http://www.aliexpress.com/store/product/addressable-WS2801-DC5V-36pixels-with-36ledss-m-led-digital-strip-non-waterproof-5m-long/701799_1309083264.html) arranged as 18 x 1m strips; nonwaterproof with 3M adhesive tape on the back
* [5V 200W powersupply](http://www.aliexpress.com/store/product/200W-Dual-Output-Switching-Power-Supply-88-264VAC-input-5V-200W-output-CE-and-ROHS-approved/701799_289599892.html)
* [TP-LINK TL-WN721N](http://www.amazon.com/TP-LINK-TL-WN721N-Wireless-Adapter-150Mbps/dp/B002ZDQHS4/ref=pd_sim_e_1) (uses Atheros chipset which is well supported)
* Powered (required?) USB hub (e.g. [Belkin Ultra-Slim](http://www.amazon.com/gp/product/B005A0B3FG/ref=wms_ohs_product?ie=UTF8&psc=1) or [Gear Head](http://www.amazon.com/Gear-Head-4-Port-Powered-UH5500ESP/dp/B004OBZ088/ref=sr_1_6?s=electronics&ie=UTF8&qid=1384228921&sr=1-6&keywords=powered+USB+hub))
* [Surge protector](http://www.amazon.com/gp/product/B0000AI0N1/ref=oh_details_o03_s00_i00?ie=UTF8&psc=1)  

##### Woodworking components

* White LT40 translucent acrylic from TAP plastics (to diffuse the LEDs)
* Silicone adhesive (like [this one](http://www.amazon.com/gp/product/B0002UEPVI/ref=noref?ie=UTF8&psc=1&s=automotive)) to glue the strips onto board
* 1/2" plywood board (to glue the LEDs to)
* Walnut-veneered 3/4" pylwood (for the frame)
* 24" long 4x4 (to help with mounting)
* [Hangman flush-to-wall hanger](http://www.amazon.com/Hangman-Heavy-Duty-Mirror-Picture-Hanger/dp/B000IU12J0/ref=sr_1_2?ie=UTF8&qid=1384233519&sr=8-2&keywords=hangman+hanger)

 
  
  
##### Beagle Bone Black setup

* [Install Ubuntu 13.04](http://elinux.org/BeagleBoardUbuntu#eMMC:_BeagleBone_Black) (not required but made my life easier)

* Install hostapd and avahi and build tools
    1. sudo apt-get install hostapd avahi-daemon build-essential




* Install ZeroMQ:
    1. wget http://download.zeromq.org/zeromq-4.0.1.tar.gz # or 3.2.3
    2. tar xzvf zeromq-4.0.1.tar.gz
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


* Install audio requirements
    1. sudo apt-get install alsa-base
    1. sudo apt-get install libportaudio0 libportaudio2 libportaudiocpp0 portaudio19-dev
    
    
* Install Python requirements
    1. sudo apt-get install python-dev python-pip
    1. sudo pip install cython pyzmq numpy pyserial
    1. sudo apt-get install libjpeg8 libjpeg62-dev libfreetype6 libfreetype6-dev
    1. Install PIL from [source](http://effbot.org/downloads/#pil) (following [this](http://stackoverflow.com/questions/8479344/pil-encoder-jpeg-not-available) advice if needed)
    1.
    1. pip install pyaudio



* To get AuroraV4 and set it up
    1. git clone https://bitbucket.org/gregfriedland/aurorav4.git 
    1. Compile the C modules: (cd AuroraViz/; python setup.py build_ext --inplace)
* To start Aurora
    1. The Visualizer: sudo PYTHONPATH=$PWD python AuroraViz/Aurora.py
    2. The Web server: node server.js