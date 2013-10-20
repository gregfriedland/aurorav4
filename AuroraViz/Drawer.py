# Define an abstract base class for Drawers and implement DrawerSettings

from AuroraViz.Config import PALETTE_SIZE
import numpy as np

class GlobalSettings(object):
    text = ""


class DrawerSettings(object):
    def __init__(self, speed, colorCycling, zoom, custom, palette, speedMultiplier):
        self.speed = speed
        self.colorCycling = colorCycling
        self.zoom = zoom
        self.custom = custom
        self.palette = palette
        self.speedMultiplier = speedMultiplier

class Drawer(object):
    NAME = "Unknown"
    
    def setup(self): pass
    def reset(self): pass
    def getName(self): return Drawer.NAME

    def getNumColors(self): return PALETTE_SIZE
    def getSettings(self): return self.settings

    def draw(self):
        speed = self.settings.speed
        colorCycling = self.settings.colorCycling
      
        self.settings.pos += speed * self.settings.speedMultiplier
        colorCyclingMultiplier = self.getNumColors()/40
        self.settings.colorIndex += colorCycling * colorCyclingMultiplier

    def __init__(self, matrix, settings, globalSettings):
        self.matrix = matrix
        self.width = matrix.width
        self.height = matrix.height
        self.settings = settings
        self.globalSettings = globalSettings
        self.settings.pos = 0
        self.settings.colorIndex = 0
    
    def setColorByIndex(self, x, y, index):
        if x < 0 or x >= self.width or y < 0 or y >= self.height: return
      
        index = (index + self.settings.colorIndex + 2*self.getNumColors()) % self.getNumColors();
  
        palette = self.settings.palette
        r = palette.r[index]
        g = palette.g[index]
        b = palette.b[index]
  
        self.matrix.set_pixel(x, y, r, g, b)

    # does not do bounds checking or overlap checking (FIX)
    def setColorsByIndex(self, xs, ys, indices):
        #print xs.shape, ys.shape, indices.shape
        assert(xs.shape == ys.shape == indices.shape)

        indices = np.mod(indices + self.settings.colorIndex + 2*self.getNumColors(), self.getNumColors())

        palette = self.settings.palette
        rs = palette.b[indices]
        gs = palette.g[indices]
        bs = palette.b[indices]

        self.matrix.set_pixels(xs, ys, rs, gs, bs)

    def setColorByRGB(self, x, y, r, g, b):
        if x < 0 or x >= self.width or y < 0 or y >= self.height: return
        self.matrix.set_pixel(x,y,r,g,b)

    def setAll(self, r, g, b):
        for x in range(self.width):
            for y in range(self.height):
                self.matrix.set_pixel(x,y,r,g,b)

