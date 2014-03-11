
from AuroraViz.Drawer import Drawer
from AuroraViz.Config import DEBUG_LEVEL, NUM_PALETTES
from AuroraViz.FindBeats import FindBeatParams
#from AuroraViz.AudioInput import AudioInput


import numpy
import random


class Bouncer(object):
  def __init__(self, **kwargs):
    self.displaySize = (32,18)
    self.center = (9,9)
    self.r = 2
    self.col = numpy.array([255,0,0])
    self.intensity = 1.0
    self.__dict__.update(kwargs)
    
    self.col = numpy.array(self.col, numpy.int)

    # make the mask
    a,b = self.center
    r = self.r

    xinds, yinds = numpy.ogrid[a-r:a+r+1,b-r:b+r+1]
    xinds = numpy.clip(xinds, 0, self.displaySize[0])
    yinds = numpy.clip(yinds, 0, self.displaySize[1])
    self.inds = xinds, yinds
    
  def draw(self, array):
    """ array is shape (width, height, 3) """
    array[self.inds[0], self.inds[1], :] = self.col * self.intensity


class BeatBouncer(Drawer):
  SPEED_MULTIPLIER = 0.07
  NAME = "BeatBouncer"
  
  def __init__(self, matrix, palette):
    super(BeatBouncer, self).__init__(matrix, palette)
    self.settings = {"Speed": 20, "ColorCycling":0, "NumBouncers":5, "Sensitivity":7}
    self.rgbs = numpy.zeros((self.width, self.height, 3), dtype=numpy.uint8)
  
    self.findBeatParams = FindBeatParams(120, 6, minOnsetsPreGroup=10, minOnsetsGroup=5, beatHoldTime=0.25, beatWaitTime=0.25,
         logScale=True, numFrames=940, energyScale=6, bundleSize=1, showBands=range(6),
         avgWindow=3, derivDist=3, derivActions=["sum"], onsetCheck=None, sensitivity=3.5, onsetWait=5)

    self.bouncers = []
    self._createBouncers(self.settings["NumBouncers"])
   
    
  def _createBouncers(self, n):
    # create the bouncers evenly spaced apart
    self.bouncers = []
    xincr = self.width / (n+1)
    for b in range(n):
      center = (xincr*(b+1), self.height/4 if b%2==0 else 3*self.height/4)
      self.bouncers.append(Bouncer(center=center, r=2, col=(0,255,0), band=b, displaySize=(self.width,self.height)))


  def getFindBeatParams(self):
    p = self.findBeatParams
    p.numGroupBands = int(self.settings["NumBouncers"])
    p.numCalcBands = p.numGroupBands * 20
    p.sensitivity = float(self.settings["Sensitivity"])/2.0
    p.showBands = range(p.numGroupBands)
    p.minOnsetsPreGroup = p.numGroupBands*2
    
    if len(self.bouncers) != p.numGroupBands:
      self._createBouncers(p.numGroupBands)
        
    return p
  

  def getSettingsRanges(self):
    return {"Palette":[1,NUM_PALETTES], "Speed":[0,100], "ColorCycling":[0,100], "NumBouncers":[3,8], "Sensitivity":[4,10]}
  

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

    beatResults, beatResultsAll = self.beatResults
    
    intensities = beatResults.getBeatIntensity()
    self.rgbs[:] = 0
    for bouncer in self.bouncers:
      bouncer.intensity = intensities[bouncer.band]
      bouncer.draw(self.rgbs)
    
    self.setColorsByRGB(self.rgbs)

    #print "".join(numpy.where(beatResultsAll["onset"], "*", " "))
    #print "".join(numpy.where(beatResults["onset"], "*", " "))
    
