from PIL import Image
from AuroraViz.Config import DEBUG_LEVEL, OUTPUT_IMAGE
import numpy as np
import array
import serial, time
from serial.tools import list_ports

class Matrix(object):
    def __init__(self, width, height, layoutLeftToRight, baud):
        self.width = width
        self.height = height
        self._layout = layoutLeftToRight
        self._data = np.zeros((width, height, 3), dtype=np.uint8)
        self._imageIter = 0
        
        try:
            ports = [port[0] for port in list_ports.comports()]
            print "Found serial ports:  " + " ".join(ports)
            self._serial = serial.Serial(port[0],baudrate=baud, timeout=0, writeTimeout=1)
            self._serial.flushInput()
            self._serial.flushOutput()
    
            print "Opening serial port: " + self._serial.name
        except serial.serialutil.SerialException, e:
            print "Error opening serial port: " + str(e)
            self._serial = None

    def update(self):
        if OUTPUT_IMAGE:
            # output data to an image for debugging purposes (runs slowly on RPi)
            if self._imageIter % 3 == 0: # only writes every 3rd image = ~10fps
                img = Image.fromarray(self._data).rotate(-90)
                img.save("public/image.png")
            self._imageIter += 1


        # load the data into an ordered array to send to the strip
        if self._serial:
            # this slows things down a lot
            if DEBUG_LEVEL >= 5:
                time.sleep(.1)
                input = self._serial.readline()
                if input: print "Serial read: " + input

            pixels = np.array([], dtype="<u1") # FIX: necessary?
            for y in range(self.height):
                if y % 2 == 1:
                    pixels = np.concatenate((pixels, self._data[::-1,y,:].ravel()))
                else:
                    pixels = np.concatenate((pixels, self._data[:,y,:].ravel()))
            if DEBUG_LEVEL >= 3:
                print "Writing %d bytes over serial; data shape=%s; " % (len(pixels.tostring()), self._data.shape,)
                print "pixelsOut=%s; pixelsIn=%s" % (pixels[:3], self._data[0,0,:])

            pixels[pixels==255] = 254 # 255 indicates the start of a new block
            
            if DEBUG_LEVEL >= 5:
                data = pixels.tostring()[:50] + chr(255)
            else:
                data = pixels.tostring() + chr(255)
            
            self._serial.write(data)


    # expects data as (width, height, 3) numpy array
    def set_pixels(self, data):
        self._data = data.copy()

    def close(self):
        self._serial.close()
        
