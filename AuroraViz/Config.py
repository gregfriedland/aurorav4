
START_DRAWER = "BeatBouncer" # the drawer to start with on boot
DEBUG_LEVEL = 1
OUTPUT_IMAGE_FREQ = 0

FPS = 40    # the desired frames per second
WIDTH = 32  # width of the display
HEIGHT = 18 # height of the display

GAMMA = 25 # 10x the gamma value used; this cant be changed willynilly; the table must be generated for the given value
STATUS_OUTPUT_TIME = 20.0 # how often in micros to output the effective FPS

NUM_PALETTES = 200  # how many palettes exist in the palette array
PALETTE_SIZE = 1024 # the number of colors to put in each palette
SETTINGS_DURATION = 30.0 # how often to change the palette

SERVER_PORT = 4243
COMM_LISTEN_TIMEOUT_MS = 0
SERIAL_BAUD_RATE = 115200
WALL_LEFT_TO_RIGHT = True

ENABLE_AUDIO = True
if ENABLE_AUDIO:
    AURORA_SLEEP_DURATION = 0.0001
else:
    AURORA_SLEEP_DURATION = 0.0025
    
DRAWERS = ["Bzr", "AlienBlob", "BeatBouncer", "Off"]


import time

class Timer:
    counts = {}
    sums = {}
    printCounts = {}
  
    def __init__(self, name, printCounts):
      self.name = name
      if name not in Timer.counts:
          Timer.counts[name] = 0
          Timer.sums[name] = 0
          Timer.printCounts[name] = printCounts
      
    def __enter__(self):
        self.startTime = time.time()
        return None
  
    def __exit__(self, type, value, traceback):
        Timer.counts[self.name] += 1
        Timer.sums[self.name] += time.time() - self.startTime

        if Timer.counts[self.name] == Timer.printCounts[self.name]:
            print "%s Timer: avg time per call = %.4fs" % \
                (self.name, Timer.sums[self.name] / Timer.counts[self.name])
            Timer.sums[self.name] = 0
            Timer.counts[self.name] = 0

# example
# with Timer("test", 100) as t:
#     serial.write("4"*1000)

      
