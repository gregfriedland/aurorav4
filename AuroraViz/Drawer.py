# Define an abstract base class for Drawers and implement DrawerSettings

import AuroraViz.Config

DRAWER_BZR = 0
DRAWER_ALIENBLOB = 1
DRAWER_TEXT = 2
DRAWER_PAINT = 3
DRAWER_TEST = 4
DRAWER_PHAGE = 5
DRAWER_OFF = 6
DRAWER_EQUALIZER = 7
DRAWER_BEATBALLS = 8
MAX_USED_DRAWER = 9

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
    def setup(self): pass
    def reset(self): pass
    def getType(self): return "Unknown"

    def getNumColors(self): return Config.PALETTE_SIZE
    def getSettings(self): return settings

    def draw(self):
        speed = settings.speed
        colorCycling = settings.colorCycling
      
        settings.pos += speed * settings.speedMultiplier
        colorCyclingMultiplier = getNumColors()/40
        settings.colorIndex += colorCycling * colorCyclingMultiplier

    def __init__(matrix, settings, globalSettings):
        self.matrix = matrix
        self.width = matrix.width
        self.height = matrix.height
        self.settings = settings
        self.globalSettings = globalSettings
        settings.pos = 0
        settings.colorIndex = 0
    
    def setColor(x, y, index):
        if x < 0 or x >= WIDTH or y < 0 or y >= HEIGHT: return
      
        index = (index + settings.colorIndex + 2*self.getNumColors()) % self.getNumColors();
  
        palette = settings.palette
        r = palette.r[index]
        g = palette.g[index]
        b = palette.b[index]
  
        self.matrix.set_pixel(x, y, r, g, b)

    def setColor(x, y, r, g, b):
        if x < 0 or x >= WIDTH or y < 0 or y >= HEIGHT: return
        self.matrix.set_pixel(x,y,r,g,b)

    def setAll(r, g, b):
        for x in range(width):
            for y in range(height):
                self.matrix.set_pixel(x,y,r,g,b)

