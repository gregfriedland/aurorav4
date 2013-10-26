# Define an abstract base class for Drawers and implement DrawerSettings

from AuroraViz.Config import PALETTE_SIZE
import numpy as np

#class DrawerSettings(object):
#    def __init__(self, speed, colorCycling, zoom, custom, palette, speedMultiplier):
#        self.speed = speed
#        self.colorCycling = colorCycling
#        self.zoom = zoom
#        self.custom = custom
#        self.palette = palette
#        self.speedMultiplier = speedMultiplier

class Drawer(object):
    NAME = "Unknown"
    
    def setup(self): pass
    def reset(self): pass

    def getNumColors(self): return PALETTE_SIZE
    def getSettings(self): pass
    def setSettings(self, settings): self.settings.update(settings)

    def draw(self):
        speed = float(self.settings["speed"])/100.0
        colorCycling = float(self.settings["colorCycling"])/100.0
      
        self.pos += speed * self.SPEED_MULTIPLIER
        colorCyclingMultiplier = self.getNumColors()/40
        self.colorIndex += colorCycling * colorCyclingMultiplier

    def __init__(self, matrix, palette):
        self.pos = 0.0
        self.colorIndex = 0
        self.matrix = matrix
        self.width = matrix.width
        self.height = matrix.height
        self.palette = palette
        self._dataBuf = np.zeros((self.width, self.height, 3), dtype=np.uint8) # preallocated buffer for pixel data
    
    def setColorsByIndex(self, indices):
        assert(indices.shape == (self.width, self.height))

        numColors = self.getNumColors()
        indices = np.mod(indices + (int(self.colorIndex) + 2*numColors), numColors)

        palette = self.palette
        rgbs = palette.rgb.take(indices.ravel(), axis=0)
        rgbs = rgbs.reshape((self.width, self.height, 3))
        self.setColorsByRGB(rgbs.astype(np.uint8))

    def setColorsByRGB(self, rgbs):
        self.matrix.set_pixels(rgbs)
        
    def setAllByRGB(self, r, g, b):
        self._dataBuf[:,:,0] = r
        self._dataBuf[:,:,1] = g
        self._dataBuf[:,:,2] = b
        self.matrix.set_pixels(self._dataBuf)

