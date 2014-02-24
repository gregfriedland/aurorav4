import sys, time, numpy
import pygame
from AuroraViz.AudioInput import AudioInput
from AuroraViz.FindBeats import FindBeats

inner = lambda x: numpy.prod(x[1:-1])

# songs:
# 1) hey ya
# 2) heart of gold
# 3) everything in its right place
# 4) black dog
# 5) power of love
# 6) yer so bad


# some windowing, simultaneous onsets
# 2:pretty good (some beats off; missed some), 4:ok, 5:good
#WINDOW, WINDOW_FUNC, FRAME_SIZE, AVG_WINDOW, DERIV_DIST, DERIV_FUNC = [0.5,1,0.5], numpy.prod, 1024, 3, 2, numpy.max
#NUM_BANDS, PLOT_BANDS, MIN_ONSETS, ONSET_CHECK, SCALE = 5, [0,2,4], 2, None, 3

# no windowing, simulatenous onsets
# 2:pretty good (misses some beats), 5:good
#WINDOW, WINDOW_FUNC, FRAME_SIZE, AVG_WINDOW, DERIV_DIST, DERIV_FUNC = None, None, 1024, 3, 2, numpy.max
#NUM_BANDS, PLOT_BANDS, MIN_ONSETS, ONSET_CHECK, SCALE = 5, [0,1,2,3,4], 2, None, 3

def last(x, axis=0):
  return x[:,-1]

# no windowing, simulatenous onsets with using lots of channels; Frequencies: [279 2605 8634]
BEAT_HOLD_TIME, BEAT_WAIT_TIME, LOG_SCALE = 0.25, 0.25, False
WINDOW, WINDOW_FUNC, FRAME_SIZE, AVG_WINDOW, DERIV_DIST, DERIV_FUNC = None, None, 1024, 1, 2, last
NUM_BANDS, PLOT_BANDS, MIN_ONSETS, ONSET_CHECK, SENSITIVITY = 64, [0,1,8], 3, None, 3.5
LOG_SCALE = False

# no windowing, simulatenous onsets with using lots of channels; Frequencies: [279 2605 8634]
#WINDOW, WINDOW_FUNC, FRAME_SIZE, AVG_WINDOW, DERIV_DIST, DERIV_FUNC = None, None, 512, 3, 2, numpy.max
#NUM_BANDS, PLOT_BANDS, MIN_ONSETS, ONSET_CHECK, SCALE = 512, [5,6,7, 29,30,31, 99,100,101], 3, "neighbor", 2.5
#LOG_SCALE = False


## Out of contention

# lots of windowing, simultaneous onsets
# 6:pretty ok (weird timing)
#WINDOW, WINDOW_FUNC = [1,1,1,1,1], numpy.prod
#NUM_BANDS, PLOT_BANDS, MIN_ONSETS, ONSET_CHECK = 11, [2,5,8], 2, None

# some windowing, no simultaneous onsets
# 1:fair (too many beats)
#WINDOW, WINDOW_FUNC = [0.5,1,0.5], numpy.prod
#NUM_BANDS, PLOT_BANDS, MIN_ONSETS, ONSET_CHECK = 5, [0,2,4], 1, None

PARAM_COLORS = {"energy":(0,255,0),
                "meanE":(255,0,0),
                "derivE":(255,255,0),
                "derivCutoffE":(0,255,255),
                "onset":(40,40,40),
                "beat":(255,255,255)
                }

WIDTH = 1000
HEIGHT = 801
BEAT_AREA_WIDTH = 200
BEAT_CIRCLE_RADIUS = HEIGHT / len(PLOT_BANDS) / 3
XINCR = 10
PLOT = True



if __name__ == "__main__":
  pygame.init()
  display = pygame.display.set_mode((WIDTH, HEIGHT))
  display.fill((0,0,0))

  ai = AudioInput(frameSize=FRAME_SIZE)
  fb = FindBeats(ai, NUM_BANDS, avgWindow=AVG_WINDOW, derivDist=DERIV_DIST, derivFunc=DERIV_FUNC, beatHoldTime=BEAT_HOLD_TIME,
                 beatWaitTime=BEAT_WAIT_TIME)
                 
  beatResults = fb.findBeats(fftWindow=None, numBands=NUM_BANDS, logScale=LOG_SCALE,
                                sensitivity=SENSITIVITY, minOnsets=MIN_ONSETS, onsetCheck=ONSET_CHECK)
  print "Frequencies:", [int(beatResults[b]["freq"]) for b in PLOT_BANDS]

  panelHeight = HEIGHT/len(PLOT_BANDS)
  lastBeatResults = None
  x = 0
  pause = False

  while True:
    # pause the plotting if any key is pressed
    events = pygame.event.get()
    if pygame.KEYUP in [event.type for event in events]: pause = False
    if pygame.KEYDOWN in [event.type for event in events]: pause = True
    if pause:
      time.sleep(0.01)
      continue
  

    beatResults = fb.findBeats(fftWindow=None, numBands=NUM_BANDS, logScale=LOG_SCALE,
                               sensitivity=SENSITIVITY, minOnsets=MIN_ONSETS, onsetCheck=ONSET_CHECK)
    for band in range(NUM_BANDS): beatResults[band]["beat"] *= 0.5

    # plot the params over time
    if PLOT:
      if lastBeatResults is not None:
        for panelNum, band in enumerate(PLOT_BANDS):
          #print calcBeatsResult[band]
          for param, color in PARAM_COLORS.items():
            pygame.draw.line(display, color, (x-XINCR,panelHeight*(panelNum+1) - lastBeatResults[band][param]*panelHeight),
                               (x,panelHeight*(panelNum+1) - beatResults[band][param]*panelHeight))

          beatIntensity = beatResults[band]["beat"]
          pygame.draw.circle(display, (0, 255*beatIntensity,0), (WIDTH-BEAT_AREA_WIDTH/2, int(panelHeight*(panelNum+0.5))), BEAT_CIRCLE_RADIUS)
    
      pygame.display.flip()
      x += XINCR
      if x >= WIDTH - BEAT_AREA_WIDTH:
        x = XINCR
        display.fill((0,0,0))

    lastBeatResults = beatResults

