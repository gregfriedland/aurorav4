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
      
        self.pos += speed * self.settings.speedMultiplier
        colorCyclingMultiplier = self.getNumColors()/40
        self.colorIndex += colorCycling * colorCyclingMultiplier

    def __init__(self, matrix, settings, globalSettings):
        self.pos = 0.0
        self.colorIndex = 0
        self.matrix = matrix
        self.width = matrix.width
        self.height = matrix.height
        self.settings = settings
        self.globalSettings = globalSettings
        self._dataBuf = np.zeros((self.width, self.height, 3), dtype=np.uint8) # preallocated buffer for pixel data
    
#    def setColorByIndex(self, x, y, index):
#        if x < 0 or x >= self.width or y < 0 or y >= self.height: return
#      
#        index = (index + self.colorIndex + 2*self.getNumColors()) % self.getNumColors();
#  
#        palette = self.settings.palette
#        r = palette.r[index]
#        g = palette.g[index]
#        b = palette.b[index]
#  
#        self.matrix.set_pixel(x, y, r, g, b)

    @profile
    def setColorsByIndex(self, indices):
        assert(indices.shape == (self.width, self.height))

        #indices = np.mod(indices + self.colorIndex + 2*self.getNumColors(), self.getNumColors())
        #indices = indices.astype(int)
        numColors = self.getNumColors()
        indices = indices.ravel() + int(self.colorIndex) + 2 * numColors
        gtNumColors = indices>numColors
        np.putmask(indices, gtNumColors, np.mod(indices.take(gtNumColors,axis=0), numColors))
        #indices[indices > numColors] = indices[indices > numColors] % numColors
        #indices = indices - (indices/numColors)*numColors

        palette = self.settings.palette
        rgbs = palette.rgb.take(indices.ravel(), axis=0)
        #print palette.rgb.shape, indices.shape, palette.rgb[indices].shape, rgbs.shape
        rgbs = rgbs.reshape((self.width, self.height, 3))
        self.setColorsByRGB(rgbs.astype(np.uint8))

#    def setColorByRGB(self, x, y, r, g, b):
#        if x < 0 or x >= self.width or y < 0 or y >= self.height: return
#        self.matrix.set_pixel(x,y,r,g,b)

    def setColorsByRGB(self, rgbs):
#        self._dataBuf[:,:,0] = rs
#        self._dataBuf[:,:,1] = gs
#        self._dataBuf[:,:,2] = bs
        self.matrix.set_pixels(rgbs)
        
    def setAllByRGB(self, r, g, b):
        self._dataBuf[:,:,0] = r
        self._dataBuf[:,:,1] = g
        self._dataBuf[:,:,2] = b
        self.matrix.set_pixels(self._dataBuf)

