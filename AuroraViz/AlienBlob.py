from AuroraViz.Drawer import Drawer
from AuroraViz.Config import DEBUG_LEVEL, NUM_PALETTES

from _AlienBlob import alienblob
import numpy as np
import random
import time

class AlienBlob(Drawer):
    SPEED_MULTIPLIER = 0.07
    NAME = "AlienBlob"
    MAX_DETAIL = 7
    DECAY = 0.5
    SETTINGS_DURATION = 30.0 # how often to randomize the settings
    
    def __init__(self, matrix, palette):
        super(AlienBlob, self).__init__(matrix, palette)
        self.settings = {"Speed": 20, "ColorCycling":10, "Zoom": 70, "Detail":4}
        self._indices = np.zeros((matrix.width, matrix.height), dtype=np.int32)
        self.lastSettingsChgTime = time.time()

    def getSettingsRanges(self):
        return {"Palette":[1,NUM_PALETTES], "Speed":[0,100], "ColorCycling":[0,100], "Zoom":[0,100], "Detail":[1,AlienBlob.MAX_DETAIL]}

    def getSettings(self):
        settings = self.settings.copy()
        settings["Palette"] = self.palette.getIndex()
        return settings

    def setup(self):
        self.pos = random.random()

    def reset(self):
        self.pos = random.random()

    def draw(self):
        super(AlienBlob, self).draw()

        currTime = time.time()
        if currTime - self.lastSettingsChgTime >= AlienBlob.SETTINGS_DURATION:
            self.randomizeSettings()
            self.lastSettingsChgTime = currTime
        
        detail = int(self.settings["Detail"])
        alienblob(self.matrix.width, self.matrix.height, self.getNumColors(), self.pos, detail, AlienBlob.DECAY, float(self.settings["Zoom"])/100.0, self._indices)
        self.setColorsByIndex(self._indices)
