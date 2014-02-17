from AuroraViz.Drawer import Drawer
from AuroraViz._Bzr import bzr
from AuroraViz.Config import NUM_PALETTES
import numpy as np
import random, math

class Bzr(Drawer):
    PRESS_RADIUS = 2
    SPEED_MULTIPLIER = 100
    NAME = "Bzr"

    def __init__(self, matrix, palette):
        super(Bzr, self).__init__(matrix, palette)
        self.settings = {"Speed":100, "ColorCycling":10, "Zoom": 63}
        self.width2 = int(matrix.width*1.8)
        self.height2 = int(matrix.height*1.8)
    
        self.state = 0
        self.lastPos = 0
        self.size = self.width2 * self.height2 * 2
        self.a = np.zeros(self.size, dtype=np.float32)
        self.b = np.zeros(self.size, dtype=np.float32)
        self.c = np.zeros(self.size, dtype=np.float32)
        self._indices = np.zeros((self.width, self.height), dtype=np.int32)
    
    def getSettingsRanges(self):
        return {"Palette":[1,NUM_PALETTES], "Speed":[0,100], "ColorCycling":[0,100], "Zoom":[0,100]}
    
    def getSettings(self):
        settings = self.settings.copy()
        settings["Palette"] = self.palette.getIndex()
        return settings
    
    def setup(self):
        self.p = 0
        self.q = 1
        self._randomDots(0, 0, self.width2, self.height2)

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

    def draw(self):
        super(Bzr, self).draw()
    
        speed = float(self.pos - self.lastPos) / Bzr.SPEED_MULTIPLIER
        self.lastPos = self.pos

        numStates = Bzr.SPEED_MULTIPLIER - int(math.pow(speed, 0.25) * (Bzr.SPEED_MULTIPLIER-1))
        if self.state >= numStates:
            self.state = numStates-1

        # now interpolate between the q and p states so we can slow things down
        # the zoom should range from (0.1 to 1) * factor
        # to use no zoom, set settings.zoom = (32 / 48 - 0.1) / 0.9 ~= 0.63
        zoom = (float(self.settings["Zoom"])/100 * 0.9 + 0.1) * self.width2 / self.width

        bzr(self.width, self.height, self.getNumColors(), self.width2, self.height2, self.state, numStates, self.p, self.q, zoom, self.a, self.b, self.c, self._indices)
        self.setColorsByIndex(self._indices)
        
        if self.state == 0:
            self.p = 1 - self.p
            self.q = 1 - self.q

#        for (int i=0; i<MAX_TOUCHES; i++) {
#            int x, y;
#            if (settings->isTouching(i, &x, &y)) {
#                float zoom = (settings->zoom * 0.9 + 0.1) * WIDTH2 / width;        
#                byte pressRadius = PRESS_RADIUS * zoom;
#                highDots(constraini(x-PRESS_RADIUS, 0, width), constraini(y-PRESS_RADIUS, 0, height), constraini(x+PRESS_RADIUS, 0, width), constraini(y+PRESS_RADIUS, 0, height));

        self.state += 1
        if self.state >= numStates:
            self.state = 0

