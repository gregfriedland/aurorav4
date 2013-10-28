from PIL import Image
from AuroraViz.Config import DEBUG_LEVEL
import numpy as np
import array
import serial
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
            self._serial = serial.Serial(port[0],baudrate=baud)
            print "Opened serial port: " + self._serial.name
        except serial.serialutil.SerialException, e:
            print "Error opening serial port: " + str(e)
            self._serial = None

    def update(self):
        # output data to an image for debugging purposes (runs slowly on RPi)
        if self._imageIter % 3 == 0: # only writes every 3rd image = ~10fps
            img = Image.fromarray(self._data)
            img.save("public/image.png")
        self._imageIter += 1


        # load the data into an ordered array to send to the strip
        if self._serial:
            data = np.swapaxes(self._data, 0, 2)
        
            for y in range(self.height):
                if (y & 1) == int(self._layout):
                    pixels = data[:,:,::-1]
                    self._serial.write(pixels.tostring())
            if DEBUG_LEVEL >= 3:
                print "Done writing data over serial"

    # expects data as (width, height, 3) numpy array
    def set_pixels(self, data):
        # reorder the data to 3,width,height
        self._data = data.copy()

        
        
