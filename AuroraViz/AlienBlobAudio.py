from AuroraViz.Drawer import Drawer
from AuroraViz.Config import DEBUG_LEVEL, NUM_PALETTES
from AuroraViz.FindBeats import FindBeatParams

from _AlienBlob import alienblob
import numpy as np
import random
import time

class AlienBlobAudio(Drawer):
    SPEED_MULTIPLIER = 0.07
    NAME = "AlienBlobAudio"
    MAX_DETAIL = 7
    DECAY = 0.5
    SETTINGS_DURATION = 30.0 # how often to randomize the settings
    
    def __init__(self, matrix, palette):
        super(AlienBlobAudio, self).__init__(matrix, palette)
        self.settings = {"Speed": 0, "ColorCycling":0, "Zoom": 70, "Detail":4}
        self._indices = np.zeros((matrix.width, matrix.height), dtype=np.int32)
        self.lastSettingsChgTime = time.time()

        self.findBeatParams = FindBeatParams(60, 3, minOnsetsPreGroup=10, minOnsetsGroup=5, beatHoldTime=0.25, beatWaitTime=0.5,
             logScale=True, numFrames=940, energyScale=6, bundleSize=1, showBands=range(3),
             avgWindow=3, derivDist=3, derivActions=["sum"], onsetCheck=None, sensitivity=3.5, onsetWait=5)

    def getFindBeatParams(self):
        return self.findBeatParams

    def getSettingsRanges(self):
        return {"Palette":[1,NUM_PALETTES], "Speed":[0,100], "ColorCycling":[0,100], "Zoom":[0,100], "Detail":[1,AlienBlobAudio.MAX_DETAIL]}

    def getSettings(self):
        settings = self.settings.copy()
        settings["Palette"] = self.palette.getIndex()
        return settings

    def setup(self):
        self.pos = random.random()

    def reset(self):
        self.pos = random.random()

    def draw(self):
        beatResults, beatResultsAll = self.beatResults
        beats = beatResults.getBeats()
        intensities = beatResults.getBeatIntensity()

        if beats[0] and beats[1] and beats[2]:
            self.colorIndex = intensities[1] * 200
        else:
            self.settings["Speed"] = (intensities[0]+intensities[1]+intensities[2]) * 80 + 10

        super(AlienBlobAudio, self).draw()

#        currTime = time.time()
#        if currTime - self.lastSettingsChgTime >= AlienBlob.SETTINGS_DURATION:
#            self.randomizeSettings()
#            self.lastSettingsChgTime = currTime

        detail = int(self.settings["Detail"])
        zoom = float(self.settings["Zoom"])/100.0
        alienblob(self.matrix.width, self.matrix.height, self.getNumColors(), self.pos, detail, AlienBlobAudio.DECAY, zoom, self._indices)
        self.setColorsByIndex(self._indices)
