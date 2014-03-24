from AuroraViz.Drawer import Drawer
from AuroraViz.Config import DEBUG_LEVEL, NUM_PALETTES
from AuroraViz.FindBeats import FindBeatParams

from _AlienBlob import alienblob
import numpy as np
import random
import time
import operator

class AlienBlobAudio(Drawer):
    SPEED_MULTIPLIER = 0.07
    NAME = "AlienBlobAudio"
    MAX_DETAIL = 7
    DECAY = 0.5
    SETTINGS_DURATION = 60.0 # how often to randomize the settings
    
    def __init__(self, matrix, palette):
        super(AlienBlobAudio, self).__init__(matrix, palette)
        self.settings = {"Speed": 0, "ColorCycling":0, "Zoom": 70, "Detail":4, "AudioSensitivity":35, "AudioBands":3}
        self._indices = np.zeros((matrix.width, matrix.height), dtype=np.int32)
        self.lastSettingsChgTime = time.time()

        self.findBeatParams = FindBeatParams(60, 3, minOnsetsPreGroup=10, minOnsetsGroup=5, beatHoldTime=0.25, beatWaitTime=0.25,
             logScale=True, numFrames=940, energyScale=6, bundleSize=1, showBands=range(3),
             avgWindow=3, derivDist=3, derivActions=["sum"], onsetCheck=None, sensitivity=3.5, onsetWait=5)

    def getFindBeatParams(self):
        p = self.findBeatParams
        p.numGroupBands = int(self.settings["AudioBands"])
        p.numCalcBands = p.numGroupBands * 20
        p.sensitivity = float(self.settings["AudioSensitivity"])/10.0
        p.showBands = range(p.numGroupBands)
        p.minOnsetsPreGroup = p.numGroupBands*2
        return p
    
    def getSettingsRanges(self):
        return {"Palette":[1,NUM_PALETTES], "Zoom":[0,100], "Detail":[1,AlienBlobAudio.MAX_DETAIL],
                "AudioSensitivity":[20,60], "AudioBands":[2,8]}

    def getSettings(self):
        settings = {s:self.settings[s] for s in self.getSettingsRanges().keys() if s != "Palette"}
        #settings = self.settings.copy()
        settings["Palette"] = self.palette.getIndex()
        return settings

    def randomizeSettings(self):
        super(AlienBlobAudio, self).randomizeSettings(["Palette","Zoom","Detail"])
    
    def setup(self):
        self.pos = random.random()

    def reset(self):
        self.pos = random.random()

    def draw(self):
        beatResults, beatResultsAll = self.beatResults
        beats = beatResults.getBeats()
        intensities = beatResults.getBeatIntensity()

        allBeats = reduce(operator.and_, [b for b in beats])
        maxIntensity = max([i for i in intensities])
        if allBeats:
            self.colorIndex = intensities[1] * 200
        else:
            self.settings["Speed"] = maxIntensity * 100 + 15

        super(AlienBlobAudio, self).draw()

        currTime = time.time()
        if currTime - self.lastSettingsChgTime >= AlienBlobAudio.SETTINGS_DURATION:
            self.randomizeSettings()
            self.lastSettingsChgTime = currTime

        detail = int(self.settings["Detail"])
        zoom = float(self.settings["Zoom"])/100.0
        alienblob(self.matrix.width, self.matrix.height, self.getNumColors(), self.pos, detail, AlienBlobAudio.DECAY, zoom, self._indices)
        self.setColorsByIndex(self._indices)
