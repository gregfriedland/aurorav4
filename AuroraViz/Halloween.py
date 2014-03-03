from AuroraViz.Drawer import Drawer
from AuroraViz.Config import DEBUG_LEVEL, NUM_PALETTES

import numpy as np
import random

class Halloween(Drawer):
  SPEED_MULTIPLIER = 0.07
  NAME = "Halloween"
  
  def __init__(self, matrix, palette):
    super(Halloween, self).__init__(matrix, palette)
    self.settings = {"Speed": 20, "ColorCycling":0, "Zoom": 70}
    self._indices = np.zeros((matrix.width, matrix.height), dtype=np.int32)
  
  def getSettingsRanges(self):
    return {"Palette":[1,NUM_PALETTES], "Speed":[0,100], "ColorCycling":[0,100], "Zoom":[0,100]}
  
  def getSettings(self):
    settings = self.settings.copy()
    settings["Palette"] = self.palette.getIndex()
    return settings
  
  def setup(self):
    self.pos = random.random()
  
  def reset(self):
    self.pos = random.random()
  
  def draw(self):
    super(Halloween, self).draw()
    
#    gradient = np.arange(0,self.getNumColors(),self.getNumColors()/self.width)
#    for y in range(self.height):
#      self._indices[:,y] = gradient
#
#    self.setColorsByIndex(self._indices)

    rgbs = np.zeros((self.width, self.height, 3), dtype=np.uint8)
    n = 40
    for i in range(n):
      rgbs[i%self.width, i/self.width, 0] = 254
      #rgbs[i%self.width, i/self.width, 1] = 2
      #rgbs[i%self.width, i/self.width, 2] = 3

    self.setColorsByRGB(rgbs)
    
    
