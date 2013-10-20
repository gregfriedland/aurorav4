from AuroraViz.Drawer import Drawer

import random
cimport cython
cimport numpy as np
import numpy as np
ctypedef np.double_t DTYPE_t

class Bzr(Drawer):
    PRESS_RADIUS = 2
    SPEED_MULTIPLIER = 100
    NAME = "bzr"
    
    def __init__(self, matrix, settings, globalSettings):
        super(Bzr, self).__init__(matrix, settings, globalSettings)
        self.width2 = matrix.width*2
        self.height2 = matrix.height*2
    
        self.state = 0
        self.lastPos = 0
        self.size = self.width2 * self.height2 * 2
        self.a = np.zeros(self.size, dtype=np.double)
        self.b = np.zeros(self.size, dtype=np.double)
        self.c = np.zeros(self.size, dtype=np.double)
    
        # prevent expensive (?) modulo ops in wraparound check
#        self.prevX = np.zeros(self.width2, dtype=int)
#        self.nextX = self.prevX.copy()
#        self.prevY = np.zeros(self.height2, dtype=int)
#        self.nextY = self.prevY.copy()

#        for x in range(self.width2):
#            self.prevX[x] = (x-1+self.width2)%self.width2
#            self.nextX[x] = (x+1+self.width2)%self.width2
#
#        for y in range(self.height2):
#            self.prevY[y] = (y-1+self.height2)%self.height2
#            self.nextY[y] = (y+1+self.height2)%self.height2

    def setup(self):
        self.p = 0
        self.q = 1
            
        self._randomDots(0, 0, self.width2, self.height2)

    def draw(self):
        super(Bzr, self).draw()
        pass

    def reset(self):
        self._randomDots(0, 0, self.width2, self.height2);

    def getName(self):
        return Bzr.NAME

    def _randomDots(self, minx, miny, maxx, maxy):
        for x in range(minx, maxx):
            for y in range(miny, maxy):
                index = x + y*self.width2 + self.p*self.width2*self.height2
                self.a[index] = random.random()
                self.b[index] = random.random()
                self.c[index] = random.random()

    def _setDots(self, minx, miny, maxx, maxy, aval, bval, cval):
        for x in range(minx, maxx):
            for y in range(miny, maxy):
                index = x + y*self.width2 + self.p*self.width2*self.height2
                self.a[index] = aval
                self.b[index] = bval
                self.c[index] = cval

    @cython.boundscheck(False) # turn of bounds-checking for entire function
    def draw(self):
        speed = (self.settings.pos - self.lastPos) / Bzr.SPEED_MULTIPLIER
        self.lastPos = self.settings.pos

        cdef int numStates = Bzr.SPEED_MULTIPLIER - np.sqrt(speed) * (Bzr.SPEED_MULTIPLIER-1)
        if self.state >= numStates:
            self.state = numStates-1

        # use local variables for speed
        cdef int x, y, ii, jj, i, j, index
        cdef double c_a, c_b, c_c
        cdef int state = self.state
        cdef int p = self.p
        cdef int q = self.q
        cdef int width2 = self.width2
        cdef int height2 = self.height2
        cdef double [:] a2 = self.a # cython memory view is fast
        cdef double [:] b2 = self.b
        cdef double [:] c2 = self.c

        if state == 0:
            for x in range(width2):
                for y in range(height2):
                    c_a = c_b = c_c = 0.0

                    for i in range(x-1, x+2):
                        ii = (i + width2) % width2
                        for j in range(y-1, y+2):
                            jj = (j + height2) % height2
                            index = ii + jj * width2 + p * width2 * height2
                            c_a += a2[index]
                            c_b += b2[index]
                            c_c += c2[index]

                    c_a /= 8.9
                    c_b /= 8.9
                    c_c /= 8.9
                    
                    index = x + y * width2 + q * width2 * height2
                    a2[index] = min(max(c_a + c_a * ( c_b - c_c ), 0), 1)
                    b2[index] = min(max(c_b + c_b * ( c_c - c_a ), 0), 1)
                    c2[index] = min(max(c_c + c_c * ( c_a - c_b ), 0), 1)
                            
            if self.p == 0:
                self.p = 1
                self.q = 0
            else:
                self.p = 0
                self.q = 1

        # now interpolate between the q and p states so we can slow things down
        # the zoom should range from (0.1 to 1) * factor
        # to use no zoom, set settings.zoom = (32 / 48 - 0.1) / 0.9 ~= 0.63
        cdef int zoom = (self.settings.zoom * 0.9 + 0.1) * self.width2 / self.width

        cdef int x2, y2
        cdef np.ndarray[DTYPE_t, ndim=3] a2_3d = self.a.reshape((width2, height2, 2))
        cdef int width = self.width
        cdef int height = self.height
        p = self.p
        q = self.q
        cdef int numCols = self.getNumColors()
        cdef np.ndarray[np.int_t, ndim=2] indices = np.zeros((width, height), dtype=int)

        for x in range(width):
            for y in range(height):
                x2 = x * zoom
                y2 = y * zoom
            
                a_val = a2_3d[x2,y2,p]*state/numStates + a2_3d[x2,y2,q]*(numStates-state)/numStates # interpolate
                indices[x,y] = a_val * (numCols-1)
        self.setColorsByIndex(indices)


#        for (int i=0; i<MAX_TOUCHES; i++) {
#            int x, y;
#            if (settings->isTouching(i, &x, &y)) {
#                float zoom = (settings->zoom * 0.9 + 0.1) * WIDTH2 / width;        
#                byte pressRadius = PRESS_RADIUS * zoom;
#                highDots(constraini(x-PRESS_RADIUS, 0, width), constraini(y-PRESS_RADIUS, 0, height), constraini(x+PRESS_RADIUS, 0, width), constraini(y+PRESS_RADIUS, 0, height));

        self.state += 1
        if self.state >= numStates:
            self.state = 0

