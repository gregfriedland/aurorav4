
from AuroraViz.Drawer import Drawer
from AuroraViz.Config import DEBUG_LEVEL, NUM_PALETTES
from AuroraViz.FindBeats import FindBeats, FindBeatParams
from AuroraViz.AudioInput import AudioInput


import numpy
import random


class Bouncer(object):
  def __init__(self, **kwargs):
    self.center = (9,9)
    self.r = 2
    self.col = (255,0,0)
    self.intensity = 1.0
    self.__dict__.update(kwargs)
    
    self.col = numpy.array(self.col, numpy.int)

    # make the mask
    
  def draw(self, array):
    """ array is shape (width, height, 3) """
    a,b = self.center
    r = self.r
    xinds = numpy.clip(numpy.arange(a-r,a+r+1), 0, array.shape[0])
    yinds = numpy.clip(numpy.arange(b-r,b+r+1), 0, array.shape[1])
    array[xinds, yinds, :] = self.col * self.intensity


class BeatBouncer(Drawer):
  SPEED_MULTIPLIER = 0.07
  NAME = "BeatBouncer"
  
  def __init__(self, matrix, palette):
    super(BeatBouncer, self).__init__(matrix, palette)
    self.settings = {"Speed": 20, "ColorCycling":0, "NumBouncers":5}
    self.rgbs = numpy.zeros((self.width, self.height, 3), dtype=numpy.uint8)
  
    self.showBands = range(5)
    #self.audioInput = AudioInput(frameSize=params.frameSize, sampleRate=params.sampleRate, bundleSize=params.bundleSize)
    #self.findBeats = FindBeats(self.audioInput, params)

    #beatResultsGroup, beatResultsAll = self.beatResults
    #print "Frequencies:", beatResultsGroup["freq"][self.showBands].astype(int)
  
    # create the bouncers evenly spaced apart
    self.bouncers = []
    self.n = self.settings["NumBouncers"]
    xincr = self.width / (self.n+1)
    y = self.height / 2
    for i, band in zip(range(self.n), self.showBands):
      self.bouncers.append(Bouncer(center=(xincr*(i+1), y), r=2, col=(0,255,0), band=band))


  def getFindBeatParams(self):
      return FindBeatParams(120, 6, minOnsetsPreGroup=10, minOnsetsGroup=5, beatHoldTime=0.25, beatWaitTime=0.25,
         logScale=True, frameSize=940, energyScale=6, bundleSize=1,
         avgWindow=3, derivDist=3, derivActions=["sum", "increasing"], onsetCheck=None, sensitivity=3.5,
         onsetWait=5)
                        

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

##    # get the beats (FIX might need to do in a second thread)
    beatResults, beatResultsAll = self.beatResults
    
    for bouncer in self.bouncers:
      bouncer.intensity = beatResults["beatIntensity"][bouncer.band]
      bouncer.draw(self.rgbs)
    
    self.setColorsByRGB(self.rgbs)

    #print "".join(numpy.where(beatResultsAll["onset"], "*", " "))
    #print "".join(numpy.where(beatResults["onset"], "*", " "))
    
