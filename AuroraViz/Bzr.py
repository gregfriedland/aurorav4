from AuroraViz.Drawer import Drawer
import numpy as np
import random
import cython


def constrain(val, low, hi):
    if val < low: return low
    elif val > hi: return hi
    else: return val

def interp(start, end, index, length):
    return end*index/length + start*(length-index)/length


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
        self.a = np.zeros((self.width2, self.height2, 2))
        self.b = np.zeros((self.width2, self.height2, 2))
        self.c = np.zeros((self.width2, self.height2, 2))
        
        # prevent expensive (?) modulo ops in wraparound check
        self.prevX = np.zeros(self.width2, dtype=int)
        self.nextX = self.prevX.copy()
        self.prevY = np.zeros(self.height2, dtype=int)
        self.nextY = self.prevY.copy()
        
        for x in range(self.width2):
            self.prevX[x] = (x-1+self.width2)%self.width2
            self.nextX[x] = (x+1+self.width2)%self.width2

        for y in range(self.height2):
            self.prevY[y] = (y-1+self.height2)%self.height2
            self.nextY[y] = (y+1+self.height2)%self.height2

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
                self.a[x,y,self.p] = random.random()
                self.b[x,y,self.p] = random.random()
                self.c[x,y,self.p] = random.random()

    def _setDots(self, minx, miny, maxx, maxy, aval, bval, cval):
        for x in range(minx, maxx):
            for y in range(miny, maxy):
                self.a[x,y,self.p] = aval
                self.b[x,y,self.p] = bval
                self.c[x,y,self.p] = cval
    @profile
    def draw(self):
        speed = (self.settings.pos - self.lastPos) / Bzr.SPEED_MULTIPLIER
        self.lastPos = self.settings.pos

        numStates = Bzr.SPEED_MULTIPLIER - np.sqrt(speed) * (Bzr.SPEED_MULTIPLIER-1)
        if self.state >= numStates:
            self.state = numStates-1
        
        # use local variables for speed
        a = self.a
        b = self.b
        c = self.c
        p = self.p
        q = self.q
        width2 = self.width2
        height2 = self.height2
        prevX, nextX = self.prevX, self.nextX
        prevY, nextY = self.prevY, self.nextY
        
        if self.state == 0:
            a_p = np.zeros((self.width2+2, self.height2+2))
            b_p = a_p.copy()
            c_p = a_p.copy()
            a_p[1:self.width2+1, 1:self.height2+1] = a[:,:,p]
            b_p[1:self.width2+1, 1:self.height2+1] = b[:,:,p]
            c_p[1:self.width2+1, 1:self.height2+1] = c[:,:,p]

            z = cython.inline("""
            int x = 3;
            return x;
            """)

            for x in range(width2):
                for y in range(height2):
                    #c_a = c_b = c_c = 0.0

                    c_a = a_p[x:x+3, y:y+3].sum()
                    c_b = b_p[x:x+3, y:y+3].sum()
                    c_c = c_p[x:x+3, y:y+3].sum()

#                    for i in range(x-1, x+2):
#                        ii = (i + width2) % width2
#                        for j in range(y-1, y+2):
#                            jj = (j + height2) % height2
#                            c_a += a[ii,jj,p]
#                            c_b += b[ii,jj,p]
#                            c_c += c[ii,jj,p]

#
#                    c_a = a[prevX[x], prevY[y], p] + \
#                        a[prevX[x], y       , p] + \
#                        a[prevX[x], nextY[y], p] + \
#                        a[x       , prevY[y], p] + \
#                        a[x       , y       , p] + \
#                        a[x       , nextY[y], p] + \
#                        a[nextX[x], prevY[y], p] + \
#                        a[nextX[x], y       , p] + \
#                        a[nextX[x], nextY[y], p]
#
#                    c_b = b[prevX[x], prevY[y], p] + \
#                        b[prevX[x], y       , p] + \
#                        b[prevX[x], nextY[y], p] + \
#                        b[x       , prevY[y], p] + \
#                        b[x       , y       , p] + \
#                        b[x       , nextY[y], p] + \
#                        b[nextX[x], prevY[y], p] + \
#                        b[nextX[x], y       , p] + \
#                        b[nextX[x], nextY[y], p]
#
#                    c_c = c[prevX[x], prevY[y], p] + \
#                        c[prevX[x], y       , p] + \
#                        c[prevX[x], nextY[y], p] + \
#                        c[x       , prevY[y], p] + \
#                        c[x       , y       , p] + \
#                        c[x       , nextY[y], p] + \
#                        c[nextX[x], prevY[y], p] + \
#                        c[nextX[x], y       , p] + \
#                        c[nextX[x], nextY[y], p]

                    c_a /= 8.9
                    c_b /= 8.9
                    c_c /= 8.9
                    
                    a[x,y,q] = constrain(c_a + c_a * ( c_b - c_c ), 0, 1)
                    b[x,y,q] = constrain(c_b + c_b * ( c_c - c_a ), 0, 1)
                    c[x,y,q] = constrain(c_c + c_c * ( c_a - c_b ), 0, 1)
                            
            if self.p == 0:
                self.p = 1
                self.q = 0
            else:
                self.p = 0
                self.q = 1
        
        # now interpolate between the q and p states so we can slow things down
        # the zoom should range from (0.1 to 1) * factor
        # to use no zoom, set settings.zoom = (32 / 48 - 0.1) / 0.9 ~= 0.63
        zoom = (self.settings.zoom * 0.9 + 0.1) * self.width2 / self.width
        a2s = interp(a[:self.width,:self.height,self.q], a[:self.width,:self.height,self.p], self.state, numStates)
        indices = (a2s * (self.getNumColors()-1)).astype(int)
#        for x in range(self.width):
#            for y in range(self.height):
#                self.setColorByIndex(x, y, indices[x,y])
        xs, ys = np.meshgrid(np.arange(self.width), np.arange(self.height), indexing='ij')
        #print xs
        self.setColorsByIndex(xs, ys, indices)
#        for x in range(self.width):
#            for y in range(self.height):
#                x2 = int(x * zoom)
#                y2 = int(y * zoom)
#
#                a2 = interp(a[x2,y2,self.q], a[x2,y2,self.p], self.state, numStates)
#                index = int(a2 * (self.getNumColors()-1))
#                self.setColorByIndex(x, y, index)



#        for (int i=0; i<MAX_TOUCHES; i++) {
#            int x, y;
#            if (settings->isTouching(i, &x, &y)) {
#                float zoom = (settings->zoom * 0.9 + 0.1) * WIDTH2 / width;        
#                byte pressRadius = PRESS_RADIUS * zoom;
#                highDots(constraini(x-PRESS_RADIUS, 0, width), constraini(y-PRESS_RADIUS, 0, height), constraini(x+PRESS_RADIUS, 0, width), constraini(y+PRESS_RADIUS, 0, height));
        self.state += 1
        if self.state >= numStates:
            self.state = 0

