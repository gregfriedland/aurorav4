from PIL import Image
import numpy as np

class Matrix(object):
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self._data = np.zeros((width, height, 3), dtype=np.uint8)
        self._imageIter = 0

    def update(self):
        # output data to an image for debugging purposes (runs slowly on RPi)
        if self._imageIter % 3 == 0: # only writes every 3rd image = ~10fps
            img = Image.fromarray(self._data)
            img.save("public/image.png")
        self._imageIter += 1

        # send data to micro
        pass

    # expects data as (width, height, 3) numpy array
    def set_pixels(self, data):
        # store pixel color
        self._data = data.copy()
