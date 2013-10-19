import time
import zmq
from AuroraViz.Config import SERVER_PORT, DEBUG_LEVEL

# Define the command types; the structure is 1-byte command, multi-byte payload, end with 255
CMD_NONE = 0x00, # noop
CMD_SET_SPEED    = 0x04, # one arg
CMD_SET_COLORCYCLING    = 0x05, # one arg
CMD_SET_ZOOM  = 0x06, # one arg
CMD_SET_CUSTOM  = 0x07, # one arg
CMD_RESET        = 0x08, # one arg (up/down)
CMD_SET_BRIGHTNESS = 0x09, # one arg
CMD_SET_PROGRAM    = 0x0B, # one arg
CMD_SET_PALETTE    = 0x0C, # one arg
CMD_SET_POSITION    = 0x0D, # one arg
CMD_SET_COLOR_INDEX    = 0x0E, # one arg
CMD_SET_TEXT  = 0x12, # text string in payload; text entry on ipad
CMD_SET_TOUCH = 0x17, # three args

cmdNumArgs = {
    "nop": 0,
    "set_speed": 1,
    "set_colorcycling": 1,
    "set_zoom": 1,
    "set_custom": 1,
    "reset": 0,
    #    "set_brightness": 1,
    "set_program": 1,
    "set_palette": 1,
    "set_position": 1,
    "set_colorindex": 1,
    "set_touch": 3,
    "set_text": 3,
}

class Commands(object):
    def __init__(self):
        self.context = zmq.Context()
        self.socket = self.context.socket(zmq.PAIR)
        self.socket.connect("tcp://localhost:" + str(SERVER_PORT)) # try IPC

        self.poller = zmq.Poller()
        self.poller.register(self.socket, zmq.POLLIN)
    

    def _process(cmd_str, drawer):
        args = cmd_str.split(" ")
        cmd = args[0]
        if len(args) - 1 != cmdNumArgs[cmd]:
            print "Received cmd with invalid # of args: " + cmd_str
            return
  
        if DEBUG_LEVEL >= 2:
            print "Processing cmd: " + cmd_str
  
        try:
            # perform the command specific actions
            if cmd == "set_text":
                globalSettings.text = args[1]
                if DEBUG_LEVEL >= 2: print "Set text: %s" % args[1]

                if drawer.getName() == "Text":
                    drawer.reset()

            elif cmd == "nop":
                if DEBUG_LEVEL >= 2: print "Nop"
            
            elif cmd == "reset":
                if DEBUG_LEVEL >= 2: print "Reset"
                drawer.reset()
            
            elif cmd == "set_speed":
                print "Set speed: %s" % args[1]
                drawer.getSettings().speed = float(args[1])

            elif cmd == "set_colorcycling":
                print "Set colorcycling: %s" % args[1]
                drawer.getSettings().colorCycling = float(args[1])

            elif cmd == "set_zoom":
                print "Set zoom: %s" % args[1]
                drawer.getSettings().zoom = float(args[1])

            elif cmd == "set_custom":
                print "Set custom: %s" % args[1]
                drawer.getSettings().zoom = float(args[1])
            
            elif cmd == "set_program":
                print "Set program: %s" % args[1]
                changeDrawer(int(args[1]) % MAX_USED_DRAWER)

            elif cmd == "set_palette":
                print "Set palette: %s" % args[1]
                drawer.palette.load(int(args[1]) % NUM_PALETTES)
                lastPaletteChgTime = time.time()

            elif cmd == "set_position":
                print "Set position: %s" % args[1]
                drawer.getSettings().pos = int(args[1])

            elif cmd == CMD_SET_COLOR_INDEX:
                print "Set color index: %s" % args[1]
                drawer.getSettings().colorIndex = int(args[1])

            elif cmd == CMD_SET_TOUCH:
                print "Touch: %s" % (" ".join(args[1:]))
                drawer.getSettings().setTouch(int(args[1]), float(args[2]), float(args[3]))
            else:
                print "Unknown command"
        except Exception, e:
            print "Error processing cmd: " + str(e)
                    
    # send the current settings values back to the controller
    def sendSettings(self, drawer):
        self.socket.send("set_speed %.2f" % drawer.getSettings().speed)
        self.socket.send("set_colorcycling %.2f" % drawer.getSettings().speed)
        self.socket.send("set_zoom %.2f" % drawer.getSettings().zoom)
        self.socket.send("set_program %d" % drawer.getType())
        self.socket.send("set_palette %d" % drawer.getSettings().palette.getIndex())
        if DEBUG_LEVEL >= 1:  print "Done sending settings"

    def sendPalette(self, drawer):
        self.socket.send("set_palette %d" % drawer.getSettings().palette.getIndex())
        if DEBUG_LEVEL >= 1:  print "Done sending palette"

    # listen for new incoming commands
    def listen(self, drawer):
        socks = dict(self.poller.poll())
    
        if self.socket in socks and socks[self.socket] == zmq.POLLIN:
            message = self.socket.recv()
            if DEBUG_LEVEL >= 2:
                print "AuroraViz received msg from AuroraServer: " + message
            self._process(message, drawer)



