# Define an abstract base class for Drawers and implement DrawerSettings

from AuroraViz.Config import PALETTE_SIZE


class GlobalSettings(object):
    text = ""


class DrawerSettings(object):
    def __init__(self, speed, colorCycling, zoom, custom, palette, speedMultiplier):
        self.speed = speed
        self.colorCycling = colorCycling
        self.zoom = zoom
        self.custom = custom
        self.palette = palette
        self.speedMultiplier = speedMultiplier

class Drawer(object):
    NAME = "Unknown"
    
    def setup(self): pass
    def reset(self): pass
    def getName(self): return Drawer.NAME

    def getNumColors(self): return PALETTE_SIZE
    def getSettings(self): return self.settings

    def draw(self):
        speed = self.settings.speed
        colorCycling = self.settings.colorCycling
      
        self.settings.pos += speed * self.settings.speedMultiplier
        colorCyclingMultiplier = self.getNumColors()/40
        self.settings.colorIndex += colorCycling * colorCyclingMultiplier

    def __init__(self, matrix, settings, globalSettings):
        self.matrix = matrix
        self.width = matrix.width
        self.height = matrix.height
        self.settings = settings
        self.globalSettings = globalSettings
        self.settings.pos = 0
        self.settings.colorIndex = 0
    
    def setColor(self, x, y, index):
        if x < 0 or x >= self.width or y < 0 or y >= self.height: return
      
        index = (index + settings.colorIndex + 2*self.getNumColors()) % self.getNumColors();
  
        palette = settings.palette
        r = palette.r[index]
        g = palette.g[index]
        b = palette.b[index]
  
        self.matrix.set_pixel(x, y, r, g, b)

    def setColor(self, x, y, r, g, b):
        if x < 0 or x >= self.width or y < 0 or y >= self.height: return
        self.matrix.set_pixel(x,y,r,g,b)

    def setAll(self, r, g, b):
        for x in range(self.width):
            for y in range(self.height):
                self.matrix.set_pixel(x,y,r,g,b)

