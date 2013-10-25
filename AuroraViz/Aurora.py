# contains the main entry point with python code for running and managing the visualizations
# and sending them to the microcontroller

import sys, time, random, numpy, os
from AuroraViz.Config import STATUS_OUTPUT_TIME, NUM_PALETTES, START_DRAWER, FPS, WIDTH, HEIGHT
from AuroraViz.Config import PALETTE_DURATION, DEBUG_LEVEL
from AuroraViz.Drawer import Drawer, GlobalSettings, DrawerSettings
from AuroraViz.Matrix import Matrix
from AuroraViz.Palette import Palette
from AuroraViz.Comm import Comm

import pyximport; pyximport.install(setup_args={"include_dirs":numpy.get_include()})
from AuroraViz.Bzr import Bzr
from AuroraViz.AlienBlob import AlienBlob


class AuroraViz(object):
    cmdNumArgs = {
        "nop": 0,
        "get_settings": 0,
        "set_speed": 1,
        "set_colorcycling": 1,
        "set_zoom": 1,
        "set_custom": 1,
        "reset": 0,
        "set_accel": 3,
        #    "set_brightness": 1,
        "set_program": 1,
        "set_palette": 1,
        "set_position": 1,
        "set_colorindex": 1,
        "set_touch": 3,
        "set_text": 3,
        "randomize_params":0,
    }
        

    def __init__(self, width, height):
        self.matrix = Matrix(width, height)
        palette = Palette(random.randint(0, NUM_PALETTES-1))
    
        self.comm = Comm()
    
        self.settings = self.createDefaultDrawerSettings(palette)
        self.globalSettings = GlobalSettings()
        self.changeDrawer(START_DRAWER) # pointer to the current drawer
        self.sendSettings()
    
        self.lastPaletteChgTime = time.time()
        self.lastPrintTime = time.time()
        self.lastUpdateTime = time.time()
        self.interval = 1.0 / FPS
        self.iter = 0

        if DEBUG_LEVEL >= 1: print "Setup done"


    # change the drawer
    def changeDrawer(self, drawerType):
        if drawerType == Bzr.NAME:
            self.drawer = Bzr(self.matrix, self.settings[Bzr.NAME], self.globalSettings)
        elif drawerType == AlienBlob.NAME:
            self.drawer = AlienBlob(self.matrix, self.settings[AlienBlob.NAME], self.globalSettings)
        else:
            print "Unknown drawer type: " + drawerType

        self.drawer.setup()
        
        self.drawer.setAllByRGB(0,0,0)
        self.matrix.update()

    # Initialize drawer settings that look good from the start
    def createDefaultDrawerSettings(self, palette):
        # globalSettings.text = startingText

        # FIX move these settings to within the class
        settings = {}
        settings[Bzr.NAME] = DrawerSettings(0.8, 0.1, 0.63, 1, palette, Bzr.SPEED_MULTIPLIER)
        settings[AlienBlob.NAME] = DrawerSettings(0.6, 0, 0.1, 1, palette, AlienBlob.SPEED_MULTIPLIER)
    #    settings[DRAWER_TEXT] = DrawerSettings(1.0,0.05,1,1, palette, 1)
    #    settings[DRAWER_TEST] = DrawerSettings(0.8, 0.1, 0.63, 1, palette, 1)
    #    settings[DRAWER_PAINT] = DrawerSettings(0,0,0,0, palette, PAINT_SPEED_MULTIPLIER)
    #    settings[DRAWER_PHAGE] = DrawerSettings(0.5,0,0,0, palette, PHAGE_SPEED_MULTIPLIER)
    #    settings[DRAWER_OFF] = DrawerSettings(0,0,0,0, palette, 1)
    #    settings[DRAWER_EQUALIZER] = DrawerSettings(0,0,0,0, palette, 1)
    #    settings[DRAWER_BEATBALLS] = DrawerSettings(0,0,0,0, palette, 1)
        return settings


    def loop(self):
        newTime = time.time()
        if newTime - self.lastUpdateTime > self.interval:
            self.drawer.draw()
            self.matrix.update()
        
            auroraViz.comm.listen(self._processCmd)
            
            # output FPS every so often
            self.iter += 1
            if newTime - self.lastPrintTime >= STATUS_OUTPUT_TIME:
                diff = newTime - self.lastPrintTime
                print "%.1f fps" % (self.iter / diff)
                self.lastPrintTime = newTime
                self.iter = 0
        
            # change the palette every so often
            if newTime - self.lastPaletteChgTime > PALETTE_DURATION:
                auroraViz.drawer.getSettings().palette.load(random.randint(0,NUM_PALETTES-1))
                #auroraViz.sendPalette()
                auroraViz.sendSettings()

                self.lastPaletteChgTime = newTime

            self.lastUpdateTime = time.time()

    def _processCmd(self, cmd_str):
        args = cmd_str.split(" ")
        cmd = args[0]
        if cmd not in AuroraViz.cmdNumArgs:
            print "Received invalid msg: " + cmd_str
            return
        elif len(args) - 1 != AuroraViz.cmdNumArgs[cmd]:
            print "Received msg with invalid # of args: " + cmd_str
            return
        
        if DEBUG_LEVEL >= 2:
            print "Processing cmd: " + cmd_str
        
        try:
            # perform the command specific actions
            if cmd == "set_text":
                self.globalSettings.text = args[1]
                if DEBUG_LEVEL >= 2: print "Set text: %s" % args[1]
                
                if self.drawer.getName() == "Text":
                    self.drawer.reset()
            
            elif cmd == "nop":
                if DEBUG_LEVEL >= 2: print "Nop"
            
            elif cmd == "reset":
                if DEBUG_LEVEL >= 2: print "Reset"
                self.drawer.reset()
            
            elif cmd == "set_speed":
                print "Set speed: %s" % args[1]
                self.drawer.getSettings().speed = float(args[1])
            
            elif cmd == "set_colorcycling":
                print "Set colorcycling: %s" % args[1]
                self.drawer.getSettings().colorCycling = float(args[1])
            
            elif cmd == "set_zoom":
                print "Set zoom: %s" % args[1]
                self.drawer.getSettings().zoom = float(args[1])
            
            elif cmd == "set_custom":
                print "Set custom: %s" % args[1]
                self.drawer.getSettings().custom = float(args[1])
            
            elif cmd == "set_program":
                print "Set program: %s" % args[1]
                self.changeDrawer(args[1])

            elif cmd == "set_palette":
                print "Set palette: %s" % args[1]
                self.drawer.getSettings().palette.load(int(args[1]) % NUM_PALETTES)
                self.lastPaletteChgTime = time.time()
            
            elif cmd == "set_position":
                print "Set position: %s" % args[1]
                self.drawer.pos = int(args[1])
            
            elif cmd == "set_colorindex":
                print "Set color index: %s" % args[1]
                self.drawer.colorIndex = int(args[1])
            
            elif cmd == "set_touch":
                print "Touch: %s" % (" ".join(args[1:]))
                self.drawer.getSettings().setTouch(int(args[1]), float(args[2]), float(args[3]))

            elif cmd == "set_accel":
                print "Acceleration: %s" % (" ".join(args[1:]))
                # do something

            elif cmd == "randomize_params":
                print "Randomizing params"
                settings = self.drawer.getSettings()
                settings.speed = random.random()
                settings.colorCycling = random.random()
                settings.zoom = random.random()
                settings.palette.load(random.randint(0,NUM_PALETTES-1))
                self.drawer.reset()
                self.sendSettings()

            elif cmd == "get_settings":
                self.sendSettings()

            else:
                print "Unknown command"
        except Exception, e:
            print "Error processing cmd: " + str(e)

    # send the current settings values back to the controller
    def sendSettings(self):
        settings = {"msg": "set_settings",
                    "speed": "%.2f" % self.drawer.getSettings().speed,
                    "colorCycling": "%.2f" % self.drawer.getSettings().colorCycling,
                    "zoom": "%.2f" % self.drawer.getSettings().zoom,
                    "custom": "%.2f" % self.drawer.getSettings().custom,
                    "palette": self.drawer.getSettings().palette.getIndex()
                    }
        self.comm.send(str(settings).replace("'","\""))
        if DEBUG_LEVEL >= 1:
            print "Done sending settings"

#    def sendPalette(self):
#        msg = {"set_palette": self.drawer.getSettings().palette.getIndex()}
#        self.comm.send(str(msg).replace("'", "\""))
#        if DEBUG_LEVEL >= 1:  print "Done sending palette"


if __name__ == "__main__":
    auroraViz = AuroraViz(WIDTH, HEIGHT)

    while True:
        auroraViz.loop()
        time.sleep(0.0025)

