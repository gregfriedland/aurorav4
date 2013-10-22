from AuroraViz.Drawer import Drawer
from AuroraViz.Config import DEBUG_LEVEL

from _AlienBlob import alienblob
import numpy as np
import random

class AlienBlob(Drawer):
    SPEED_MULTIPLIER = 0.07
    NAME = "AlienBlob"
    DETAIL = 5
    DECAY = 0.5
    
    def __init__(self, matrix, settings, globalSettings):
        super(AlienBlob, self).__init__(matrix, settings, globalSettings)
        self._indices = np.zeros((matrix.width, matrix.height), dtype=np.int32)

    def setup(self):
        self.pos = random.random()

    def reset(self):
        self.pos = random.random()

    def draw(self):
        super(AlienBlob, self).draw()

        alienblob(self.matrix.width, self.matrix.height, self.getNumColors(), self.pos, AlienBlob.DETAIL, AlienBlob.DECAY, self._indices)
        self.setColorsByIndex(self._indices)
