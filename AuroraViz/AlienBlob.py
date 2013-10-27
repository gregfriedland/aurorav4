from AuroraViz.Drawer import Drawer
from AuroraViz.Config import DEBUG_LEVEL, NUM_PALETTES

from _AlienBlob import alienblob
import numpy as np
import random

class AlienBlob(Drawer):
    SPEED_MULTIPLIER = 0.07
    NAME = "AlienBlob"
    MAX_DETAIL = 7
    DECAY = 0.5
    
    def __init__(self, matrix, palette):
        super(AlienBlob, self).__init__(matrix, palette)
        self.settings = {"speed": 20, "colorCycling":10, "zoom": 70, "custom": 50, "detail":4}
        self._indices = np.zeros((matrix.width, matrix.height), dtype=np.int32)

    def getSettingsRanges(self):
        return {"palette":[1,NUM_PALETTES], "speed":[0,100], "colorCycling":[0,100], "zoom":[0,100], "detail":[1,AlienBlob.MAX_DETAIL]}

    def getSettings(self):
        settings = self.settings.copy()
        settings["palette"] = self.palette.getIndex()
        return settings

    def setup(self):
        self.pos = random.random()

    def reset(self):
        self.pos = random.random()

    def draw(self):
        super(AlienBlob, self).draw()

        detail = int(self.settings["detail"])
        alienblob(self.matrix.width, self.matrix.height, self.getNumColors(), self.pos, detail, AlienBlob.DECAY, float(self.settings["zoom"])/100.0, self._indices)
        self.setColorsByIndex(self._indices)
