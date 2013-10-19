from AuroraViz.Drawer import Drawer

class Bzr(Drawer):
    SPEED_MULTIPLIER = 1
    NAME = "bzr"
    
    def __init__(self, matrix, settings, globalSettings):
        super(Bzr, self).__init__(matrix, settings, globalSettings)

    def setup(self):
        pass

    def draw(self):
        super(Bzr, self).draw()
        pass

    def reset(self):
        pass

    def getName(self):
        return Bzr.NAME

