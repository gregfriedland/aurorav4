from AuroraViz.Drawer import Drawer
from AuroraViz.Config import DEBUG_LEVEL

from Perlin import pnoise_harmonics
import random

cimport cython
cimport numpy as np
import numpy as np
ctypedef np.double_t DTYPE_t

class AlienBlob(Drawer):
    SPEED_MULTIPLIER = 7
    NAME = "AlienBlob"

    def __init__(self, matrix, settings, globalSettings):
        super(AlienBlob, self).__init__(matrix, settings, globalSettings)

        # precalculate 1 period of the sine wave (360 degrees)
        self.sineTable = np.sin(np.arange(360) / (2 * np.pi))

    def setup(self):
        self.incr = 0.03125
        self.noiseMult = 10
        self.pos = random.random()

    def reset(self):
        self.pos = random.random()

    @cython.boundscheck(False) # turn of bounds-checking for entire function
    def draw(self):
        super(AlienBlob, self).draw()

        cdef int x, y, index, width, height, numColors, deg
        cdef double n, noiseMult, multiplier, incr2, xx, yy, zz, h, rad, pi

        numColors = self.getNumColors()
        width, height = self.width, self.height
        noiseMult = self.noiseMult
        pi = np.pi
        
        multiplier = self.settings.zoom * 10
        incr2 = self.incr * multiplier
        yy = 0
        zz = self.settings.pos / 100.0

        cdef np.ndarray[np.int_t, ndim=2] indices = np.zeros((width, height), dtype=int)
        cdef double [:] sineTable = self.sineTable

        for y in range(height):
            xx = 0
            for x in range(width):
                n = pnoise_harmonics(xx, yy, zz, 3, 0.5)
                rad = (n * noiseMult + 4 * pi)
                deg = <int>(rad * 180 / (2 * pi)) % 360
                
                h = (sineTable[deg] + 1) / 2
                indices[x,y] = <int>(h * (numColors-1))
#                if DEBUG_LEVEL >= 5 and x == 0 and y == 0:
#                    print "Alien n=%.2f sin(%d) -> %d" % (n, deg, index)

                xx += incr2
            yy += incr2

        self.setColorsByIndex(indices)
