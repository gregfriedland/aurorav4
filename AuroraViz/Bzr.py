from AuroraViz.Drawer import Drawer, DRAWER_BZR

class Bzr(Drawer):
    SPEED_MULTIPLIER = 1
    
    def __init__(self, matrix, settings, globalSettings):
        super(Bzr, self).__init__(matrix, settings, globalSettings)

    def setup(self):
        pass

    def draw(self):
        super(Bzr, self).draw()
        pass

    def reset(self):
        pass

    def getType(self):
        return DRAWER_BZR

