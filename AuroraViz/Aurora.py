# contains the main entry point with python code for running and managing the visualizations
# and sending them to the microcontroller

import sys, time, random, numpy, os, ast, traceback
from AuroraViz.Config import STATUS_OUTPUT_TIME, NUM_PALETTES, START_DRAWER, FPS, WIDTH, HEIGHT, ENABLE_AUDIO, AURORA_SLEEP_DURATION
from AuroraViz.Config import SETTINGS_DURATION, DEBUG_LEVEL, DRAWERS, WALL_LEFT_TO_RIGHT, SERIAL_BAUD_RATE, Timer
from AuroraViz.Drawer import Drawer
from AuroraViz.Matrix import Matrix
from AuroraViz.Palette import Palette
from AuroraViz.Comm import Comm
from AuroraViz.Timer import Timer

from AuroraViz.FindBeats import FindBeatParams
from AuroraViz.AudioInput import AudioInput
import pyximport
pyximport.install(inplace=True)
import AuroraViz.cFindBeats as FindBeats


class AuroraViz(object):
    def __init__(self, matrix):
        palette = Palette(random.randint(0, NUM_PALETTES-1))
    
        self.matrix = matrix
        self.comm = Comm()
    
        self.drawer = self.getNewDrawer(START_DRAWER, palette)
        #self.sendSettings()
    
        self.lastSettingsChgTime = time.time()
        self.lastPrintTime = time.time()
        self.lastUpdateTime = time.time()
        self.interval = 1.0 / FPS
        self.iter = 0

        self.audioInput = self.findBeats = self.findBeatParams = None
        
        if DEBUG_LEVEL >= 1: print "Setup done"


    # change the drawer
    def getNewDrawer(self, drawerType, palette):
        try:
            cls = getattr(__import__(drawerType), drawerType)
            drawer = cls(self.matrix, palette)
        except Exception, e:
            import traceback
            traceback.print_exc()
            raise Exception("Error instantiating class of type %s: %s" % (drawerType, e))
        
        drawer.setAllByRGB(0,0,0)
        drawer.setup()
        return drawer


    def loop(self):

        if ENABLE_AUDIO:
            fbParams = self.drawer.getFindBeatParams()
            if fbParams is None:
                self.findBeats = None
                self.drawer.updateBeatResults(None)
            else:
                fbParamsChanged = fbParams != self.findBeatParams
                if self.audioInput is None:
                    self.audioInput = AudioInput(frameSize=fbParams.frameSize, sampleRate=fbParams.sampleRate, bundleSize=fbParams.bundleSize)
                    
                if self.findBeats is None or fbParamsChanged:
                    if fbParamsChanged: print "FindBeatParams have changed; restarting"
                    self.findBeats = FindBeats.FindBeats(fbParams)
                    beatResultsGroup, beatResultsAll = self.findBeats.findBeats(self.audioInput.get()) # FIX A better way to get frequencies
                    print "Frequencies:", beatResultsGroup["freq"][fbParams.showBands].astype(int)
                
                # getting the audio data, look for beats and pass it to the drawer
                with Timer("Audio",250):
                    data = self.audioInput.get()
                with Timer("Beats",250):
                    beatResults = self.findBeats.findBeats(data)
                self.drawer.updateBeatResults(beatResults)
            self.findBeatParams = fbParams
                
        
        newTime = time.time()
        if newTime - self.lastUpdateTime > self.interval:
            self.lastUpdateTime = newTime

            with Timer("Draw",250):
                self.drawer.draw()
            
            #with Timer("matrix.update()", 50) as t:
            with Timer("Matrix",250):
                self.matrix.update()
        
            with Timer("Comm",250):
                auroraViz.comm.listen(self._processCmd)
            
            # output FPS every so often
            if DEBUG_LEVEL >= 0:
                self.iter += 1
                if newTime - self.lastPrintTime >= STATUS_OUTPUT_TIME:
                    diff = newTime - self.lastPrintTime
                    print "%.1f fps" % (self.iter / diff)
                    self.lastPrintTime = newTime
                    self.iter = 0
        
            # change the settings every so often
            if newTime - self.lastSettingsChgTime > SETTINGS_DURATION:
                self.randomizeSettings()
#                auroraViz.drawer.palette.load(random.randint(0,NUM_PALETTES-1))
#                self.lastPaletteChgTime = newTime


    def _processCmd(self, cmd_str):
        try:
            #print cmd_str
            data = ast.literal_eval(cmd_str)
            cmd = data["cmd"]
            if DEBUG_LEVEL >= 2:
                print "Processing cmd: " + cmd_str
            
            if cmd == "nop":
                if DEBUG_LEVEL >= 2: print "Nop"
            
            elif cmd == "reset":
                if DEBUG_LEVEL >= 2: print "Reset"
                self.drawer.reset()
            
            elif cmd == "set_settings":
                if DEBUG_LEVEL >= 1:
                    print "Set settings: %s" % str(data["settings"])
                self.drawer.setSettings(data["settings"])
                self.sendEmpty(data)
                    
                paletteIndex = int(data["settings"]["Palette"])
                if paletteIndex != self.drawer.palette.getIndex():
                    self.drawer.palette.load(paletteIndex % NUM_PALETTES)
                
                self.lastSettingsChgTime = time.time()

            elif cmd == "set_program":
                if DEBUG_LEVEL >= 1:
                    print "Set program: %s" % data["arg"]
                self.drawer = self.getNewDrawer(data["arg"], self.drawer.palette)
                self.sendSettings(data)

#            elif cmd == "set_position":
#                print "Set position: %s" % args[1]
#                self.drawer.pos = int(args[1])
#            
#            elif cmd == "set_colorindex":
#                print "Set color index: %s" % args[1]
#                self.drawer.colorIndex = int(args[1])

#            elif cmd == "set_touch":
#                print "Touch: %s" % (" ".join(args[1:]))
#                self.drawer.getSettings().setTouch(int(args[1]), float(args[2]), float(args[3]))

#            elif cmd == "set_accel":
#                print "Acceleration: %s" % (" ".join(args[1:]))
#                # do something

            elif cmd == "randomize_settings":
                self.randomizeSettings()
                self.sendSettings(data)
            
            elif cmd == "get_settings":
                self.sendSettings(data)
                
            elif cmd == "get_programs":
                self.sendPrograms(data)

            else:
                print "Unknown command: %s" % (cmd_str)
        except Exception, e:
            print "Error processing cmd %s: %s" % (cmd_str, e)
            traceback.print_exc()

    def randomizeSettings(self):
        if DEBUG_LEVEL >= 1:
            print "Randomizing settings"
        settings = {}
        settingsRanges = self.drawer.getSettingsRanges()
        for setting, (min,max) in settingsRanges.items():
            settings[setting] = random.randint(min,max)
        self.drawer.palette.load(settings["Palette"]-1)
        self.drawer.setSettings(settings)
        self.drawer.reset()
        
        self.lastSettingsChgTime = time.time()
    
    # send the current settings values back to the controller
    def sendSettings(self, data):
        data["settings"] = self.drawer.getSettings().copy()
        self.comm.send(str(data).replace("'","\""))
        if DEBUG_LEVEL >= 3:
            print "Done sending settings: " + str(self.drawer.getSettings())

    def sendPrograms(self, data):
        data["settingsRanges"] = self.drawer.getSettingsRanges().copy()
        data["programs"] = DRAWERS
        data["settings"] = self.drawer.getSettings().copy()
        self.comm.send(str(data).replace("'","\""))
        if DEBUG_LEVEL >= 1:
            print "Done sending programs: " + str(data)

    def sendEmpty(self,data):
        self.comm.send(str(data).replace("'","\""))


if __name__ == "__main__":
    matrix = Matrix(WIDTH, HEIGHT, WALL_LEFT_TO_RIGHT, SERIAL_BAUD_RATE)
    auroraViz = AuroraViz(matrix)
        
    try:
        while True:
            auroraViz.loop()
            time.sleep(AURORA_SLEEP_DURATION)
    except (KeyboardInterrupt, Exception):
        import traceback
        traceback.print_exc()
        
        print "\nClosing serial port before exit"
        matrix.close()

