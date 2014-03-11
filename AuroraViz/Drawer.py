# Define an abstract base class for Drawers and implement DrawerSettings

from AuroraViz.Config import PALETTE_SIZE, DEBUG_LEVEL
import numpy as np
import random
import pyximport; pyximport.install(setup_args={"include_dirs":np.get_include()}, reload_support=True)
from AuroraViz.DrawUtils import getLEDValsFromIndices

class Drawer(object):
    NAME = "Unknown"
    
    def setup(self): pass
    def reset(self): pass

    def getNumColors(self): return PALETTE_SIZE
    def getSettings(self): pass
    def setSettings(self, settings): 
        if DEBUG_LEVEL >= 1:
            print "Set settings: %s" % str(settings)
        self.settings.update(settings)

    def draw(self):
        speed = float(self.settings["Speed"])/100.0
        colorCycling = float(self.settings["ColorCycling"])/100.0
      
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
        self._pixels = np.zeros(self.width*self.height*3, dtype=np.uint8) # R11,G11,B11,R12,G12,B12,...
        self.beatResults = None
        
        
    def setColorsByIndex(self, indices):
        """ 
        indices has shape (width,height) with int values corresponding to a palette index
        """
        assert(indices.shape == (self.width, self.height))
        
        indices = (indices + int(self.colorIndex)) % self.getNumColors()
        getLEDValsFromIndices(indices, self.palette.r, self.palette.g, self.palette.b, self._pixels)
        self.matrix.set_pixels(self._pixels)


    def setColorsByRGB(self, rgbs):
        """ 
        rgbs has shape (width,height,3) with values corresponding to rgb
        """
        self._pixels = rgbs.swapaxes(0,1).ravel()
        self.matrix.set_pixels(self._pixels)


    def setAllByRGB(self, r, g, b):
        self._pixels[0::3] = r
        self._pixels[1::3] = g
        self._pixels[2::3] = b
        self.matrix.set_pixels(self._pixels)

    
    def getFindBeatParams(self):
        return None
    
    
    def updateBeatResults(self, beatResults):
        self.beatResults = beatResults
        
    
    def randomizeSettings(self, settingNames=None):
        settings = self.settings
        settingsRanges = self.getSettingsRanges()
        for setting, (min,max) in settingsRanges.items():
            if settingNames is None or setting in settingNames:
                settings[setting] = random.randint(min,max)
        if DEBUG_LEVEL >= 1:
            print "Randomizing settings"
        self.setSettings(settings)
        self.palette.load(settings["Palette"]-1)
        self.reset()
        