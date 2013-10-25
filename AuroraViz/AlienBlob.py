from AuroraViz.Drawer import Drawer
from AuroraViz.Config import DEBUG_LEVEL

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
        self.settings = {"speed": 0.6, "colorCycling":0, "zoom": 0.1, "custom": 0.5}
        self._indices = np.zeros((matrix.width, matrix.height), dtype=np.int32)

    def setup(self):
        self.pos = random.random()

    def reset(self):
        self.pos = random.random()

    def draw(self):
        super(AlienBlob, self).draw()

        alienblob(self.matrix.width, self.matrix.height, self.getNumColors(), self.pos, int(self.settings["custom"] *
                  AlienBlob.MAX_DETAIL), AlienBlob.DECAY, self.settings["zoom"], self._indices)
        self.setColorsByIndex(self._indices)
