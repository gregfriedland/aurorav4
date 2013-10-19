# contains the main entry point with python code for running and managing the visualizations
# and sending them to the microcontroller

import sys, time, random
from AuroraViz.Config import STATUS_OUTPUT_TIME, NUM_PALETTES, START_DRAWER, FPS, WIDTH, HEIGHT
from AuroraViz.Config import PALETTE_DURATION, DEBUG_LEVEL
from AuroraViz.Drawer import Drawer, GlobalSettings, DrawerSettings, DRAWER_BZR
from AuroraViz.Matrix import Matrix
from AuroraViz.Palette import Palette
from AuroraViz.Commands import Commands
from AuroraViz.Bzr import Bzr

# change the drawer
def changeDrawer(drawerType, cmds, settings, globalSettings, matrix):
#    if drawerType == DRAWER_TEXT:
#        drawer = TextDrawer(WIDTH, HEIGHT, settings[DRAWER_TEXT], globalSettings)
    if drawerType == DRAWER_BZR:
        drawer = Bzr(matrix, settings[DRAWER_BZR], globalSettings)
#    elif drawerType == DRAWER_TEST:
#        drawer = TestDrawer(WIDTH, HEIGHT, settings[DRAWER_TEST], &globalSettings)
#    elif drawerType == DRAWER_ALIENBLOB:
#        drawer = AlienBlob(WIDTH, HEIGHT, settings[DRAWER_ALIENBLOB], &globalSettings)
#    elif drawerType == DRAWER_PAINT:
#        drawer = PaintDrawer(WIDTH, HEIGHT, settings[DRAWER_PAINT], &globalSettings)
#    elif drawerType == DRAWER_PHAGE:
#        drawer = PhageDrawer(WIDTH, HEIGHT, settings[DRAWER_PHAGE], &globalSettings)
#    elif drawerType == DRAWER_OFF:
#        drawer = OffDrawer(WIDTH, HEIGHT, settings[DRAWER_OFF], &globalSettings)

    drawer.setup()
    cmds.sendSettings(drawer)
    
    drawer.setAll(0,0,0)
    matrix.update()

    return drawer


# Initialize drawer settings that look good from the start
def createDefaultDrawerSettings(palette):
    # globalSettings.text = startingText

    settings = {}
    settings[DRAWER_BZR] = DrawerSettings(0.8, 0.1, 0.63, 1, palette, Bzr.SPEED_MULTIPLIER)
#    settings[DRAWER_TEXT] = DrawerSettings(1.0,0.05,1,1, palette, 1)
#    settings[DRAWER_TEST] = DrawerSettings(0.8, 0.1, 0.63, 1, palette, 1)
#    settings[DRAWER_ALIENBLOB] = DrawerSettings(0.6, 0.1, 0.1, 1, palette, ALIENBLOB_SPEED_MULTIPLIER)
#    settings[DRAWER_PAINT] = DrawerSettings(0,0,0,0, palette, PAINT_SPEED_MULTIPLIER)
#    settings[DRAWER_PHAGE] = DrawerSettings(0.5,0,0,0, palette, PHAGE_SPEED_MULTIPLIER)
#    settings[DRAWER_OFF] = DrawerSettings(0,0,0,0, palette, 1)
#    settings[DRAWER_EQUALIZER] = DrawerSettings(0,0,0,0, palette, 1)
#    settings[DRAWER_BEATBALLS] = DrawerSettings(0,0,0,0, palette, 1)
    return settings


if __name__ == "__main__":
    palette = Palette(random.randint(0, NUM_PALETTES-1))

    lastPaletteChgTime = time.time()
    lastPrintTime = time.time()
    lastUpdateTime = time.time()
    interval = 1.0 / FPS
    iter = 0
    matrix = Matrix(WIDTH, HEIGHT)

    cmds = Commands()
    
    settings = createDefaultDrawerSettings(palette)
    globalSettings = GlobalSettings()
    drawer = changeDrawer(START_DRAWER, cmds, settings, globalSettings, matrix) # pointer to the current drawer
    
    if DEBUG_LEVEL >= 1: print "Setup done"

    while True:
        newTime = time.time()
        if newTime - lastUpdateTime > interval:
            lastUpdateTime = newTime
            
            drawer.draw()
            matrix.update()

            # output FPS every so often
            iter += 1
            if newTime - lastPrintTime >= STATUS_OUTPUT_TIME:
                diff = newTime - lastPrintTime
                print "%.1f fps" % (iter / diff)
                lastPrintTime = newTime
                iter = 0
  
        # change the palette every so often
        if newTime - lastPaletteChgTime > PALETTE_DURATION:
            drawer.palette.load(random.randint(0,NUM_PALETTES-1))
            cmds.sendSettings(drawer)
            lastPaletteChgTime = newTime
    
        cmds.listen(drawer)

