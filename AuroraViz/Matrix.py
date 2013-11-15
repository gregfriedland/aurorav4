from PIL import Image
from AuroraViz.Config import DEBUG_LEVEL, OUTPUT_IMAGE_FREQ
import numpy as np
import array
import serial, time
from serial.tools import list_ports

import pyximport; pyximport.install(setup_args={"include_dirs":np.get_include()}, reload_support=True)
from AuroraViz.DrawUtils import flipPixelRows

END_CHAR = chr(255)

class Matrix(object):
    def __init__(self, width, height, layoutLeftToRight, baud):
        self.width = width
        self.height = height
        self._layout = layoutLeftToRight
        self._imageIter = 0
        self._pixels = np.zeros(width*height*3, dtype=np.uint8)
        
        try:
            ports = [port[0] for port in list_ports.comports()]
            print "Found serial ports:  " + " ".join(ports)
            self._serial = serial.Serial(ports[-1], writeTimeout=0)

            print "Opening serial port: " + self._serial.name
        except serial.serialutil.SerialException, e:
            print "Error opening serial port: " + str(e)
            self._serial = None

    def _writeImage(self):
        if OUTPUT_IMAGE_FREQ:
            # output data to an image for debugging purposes (runs slowly on RPi)
            if self._imageIter % OUTPUT_IMAGE_FREQ == 0:
                data = self._pixels.reshape((self.height, self.width, 3)).swapaxes(0,1)
                img = Image.fromarray(data).rotate(-90)
#                img = Image.fromarray(self._pixels).rotate(-90)
                img.save("public/image.png")
            self._imageIter += 1


    def _formatSerialData(self):
        # this slows things down a lot
        if DEBUG_LEVEL >= 5:
            time.sleep(.1)
            input = self._serial.readline()
            if input: print "Serial read: " + input
        
        # flip values in alternative rows to account for snaking of the strip
        # and max values at 254
        flipPixelRows(self.width, self.height, 254, self._layout, self._pixels)
        
        
#        #pixels = np.zeros(self.width*self.height*3, dtype=np.uint8) # []
#        #pixels = np.swapaxes(self._data, 0, 1).ravel() # order of axes we want in 1D is z,x,y
#        pixels = []
#        
#        for y in range(self.height):
#            if y % 2 == 1:
#                #pixels[self.width*y*3:self.width*(y+1)*3] = self._data[::-1,y,:].ravel()
#                pixels += [self._pixels[::-1,y,:].flatten()]
##                start = self.width*y*3
##                end = self.width*(y+1)*3
##                pixels[start:end] = pixels[start:end][::-1]
#            else:
#                #pixels[self.width*y*3:self.width*(y+1)*3] = self._data[:,y,:].ravel()
#                pixels += [self._pixels[:,y,:].flatten()]
#        pixels = np.concatenate(pixels)
#
#        pixels[pixels==255] = 254 # 255 indicates the start of a new block

        if DEBUG_LEVEL >= 5:
            data = self._pixels.tostring()[:50] + END_CHAR
        else:
            data = self._pixels.tostring() + END_CHAR

        if DEBUG_LEVEL >= 3:
            print "Writing %d bytes over serial" % (len(data))

        return data
        

    def update(self):
        self._writeImage()

        # load the data into an ordered array to send to the strip
        if self._serial:
            data = self._formatSerialData()
            self._serial.write(data)


    # expects data as (width, height, 3) numpy array
    def set_pixels(self, pixels):
        self._pixels = pixels.copy()

    def close(self):
        self._serial.close()
        
