from AuroraViz.Drawer import Drawer
from AuroraViz.Config import DEBUG_LEVEL, NUM_PALETTES
from AuroraViz.FindBeats import FindBeats, FindBeatParams
from AuroraViz.AudioInput import AudioInput


import numpy as np
import random


class Bouncer(object):
  def __init__(self, **kwargs):
    self.center = (9,9)
    self.r = 4, 4
    self.col = (255,0,0)
    self.intensity = 1.0
    self.__dict__.update(kwargs)

  def draw(self, array):
    """ array is shape (width, height, 3) """
    nx, ny, nz = array.shape
    a,b = self.center
    y,x = np.ogrid[-a:nx-a, -b:ny-b]
    mask = x*x + y*y <= self.r**2

    array[:,:,0][mask] = self.col[0] * self.intensity
    array[:,:,1][mask] = self.col[1] * self.intensity
    array[:,:,2][mask] = self.col[2] * self.intensity


class BeatBouncer(Drawer):
  SPEED_MULTIPLIER = 0.07
  NAME = "BeatBouncer"
  
  def __init__(self, matrix, palette):
    super(BeatBouncer, self).__init__(matrix, palette)
    self.settings = {"Speed": 20, "ColorCycling":0, "NumBouncers":3}
    self.rgbs = np.zeros((self.width, self.height, 3), dtype=np.uint8)
  
    params = FindBeatParams(120, 6, minOnsetsPreGroup=15, minOnsetsGroup=10, beatHoldTime=0.25, beatWaitTime=0.25,
                                     logScale=True, frameSize=940, energyScale=6, bundleSize=1,
                                     avgWindow=3, derivDist=3, derivActions=["sum"], onsetCheck=None, sensitivity=3,
                                     onsetWait=5)
    self.showBands = range(3)
    self.audioInput = AudioInput(frameSize=params.frameSize, sampleRate=params.sampleRate, bundleSize=params.bundleSize)
    self.findBeats = FindBeats(self.audioInput, params)

    beatResultsGroup, beatResultsAll = self.findBeats.findBeats()
    print "Frequencies:", beatResultsGroup["freq"][self.showBands].astype(int)
  
    # create the bouncers evenly spaced apart
    self.bouncers = []
    self.n = self.settings["NumBouncers"]
    xincr = self.width / (self.n+1)
    y = self.height / 2
    for i, band in zip(range(self.n), self.showBands):
      self.bouncers.append(Bouncer(center=(xincr*(i+1), y), r=2, col=(0,255,0), band=band))

  
  def getSettingsRanges(self):
    return {"Palette":[1,NUM_PALETTES], "Speed":[0,100], "ColorCycling":[0,100], "NumChannels":[3,6]}
  
  def getSettings(self):
    settings = self.settings.copy()
    settings["Palette"] = self.palette.getIndex()
    return settings
  
  def setup(self):
    self.pos = random.random()
  
  def reset(self):
    self.pos = random.random()
  
  def draw(self):
    super(BeatBouncer, self).draw()
    
    # get the beats (FIX might need to do in a second thread)
    beatResults, beatResultsAll = self.findBeats.findBeats()
    
    for bouncer in self.bouncers:
      bouncer.intensity = beatResults["beatIntensity"][bouncer.band]
      bouncer.draw(self.rgbs)
    
    self.setColorsByRGB(self.rgbs)
    
    
