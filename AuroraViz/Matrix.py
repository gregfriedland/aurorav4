from PIL import Image
import numpy as np

class Matrix(object):
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.data = np.zeros((width, height, 3), dtype=np.uint8)

    def update(self):
        # output data to an image for debugging purposes
        img = Image.fromarray(self.data)
        img.save("public/image.png")
    
        # send data to micro
        pass

    def set_pixel(self, x, y, r, g, b):
        # store pixel color
        self.data[x,y,:] = (r,g,b)

    def set_pixels(self, rs, gs, bs):
        # store pixel color
        self.data[:,:,0] = rs
        self.data[:,:,1] = gs
        self.data[:,:,2] = bs
