from PIL import Image
import numpy as np

class Matrix(object):
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self._data = np.zeros((width, height, 3), dtype=np.uint8)

    def update(self):
        # output data to an image for debugging purposes (runs slowly on RPi)
#        img = Image.fromarray(self._data)
#        img.save("public/image.png")

        # send data to micro
        pass

    def set_pixel(self, x, y, r, g, b):
        # store pixel color
        self._data[x,y,:] = (r,g,b)
    
    # expects data as (width, height, 3) numpy array
    def set_pixels(self, data):
        # store pixel color
        self._data = data.copy()
