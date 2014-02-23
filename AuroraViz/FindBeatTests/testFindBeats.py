import sys, time, numpy
import pygame
from AuroraViz.AudioAnalyzer import AudioAnalyzer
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
# 4:ok, 5:good
#WINDOW, WINDOW_FUNC = [0.5,1,0.5], numpy.prod
#NUM_BANDS, PLOT_BANDS, MIN_ONSETS, ONSET_CHECK = 5, [0,2,4], 2, None

# no windowing, simulatenous onsets
# 2:pretty good (misses some beats), 5:good
#WINDOW, WINDOW_FUNC = None, None
#NUM_BANDS, PLOT_BANDS, MIN_ONSETS, ONSET_CHECK = 5, [0,2,4], 2, None


## Out of contention

# lots of windowing, simultaneous onsets
# 6:pretty ok (weird timing)
#WINDOW, WINDOW_FUNC = [1,1,1,1,1], numpy.prod
#NUM_BANDS, PLOT_BANDS, MIN_ONSETS, ONSET_CHECK = 11, [2,5,8], 2, None

# some windowing, no simultaneous onsets
# 1:fair (too many beats)
#WINDOW, WINDOW_FUNC = [0.5,1,0.5], numpy.prod
#NUM_BANDS, PLOT_BANDS, MIN_ONSETS, ONSET_CHECK = 5, [0,2,4], 1, None

# no windowing, simulatenous neighbor onsets
# 5:fair
#WINDOW, WINDOW_FUNC = None, None
#NUM_BANDS, PLOT_BANDS, MIN_ONSETS, ONSET_CHECK = 11, [2,5,8], 2, "neighbor"


PARAM_COLORS = {"energy":(0,128,0),
                "meanE":(128,0,0),
                "derivE":(255,255,0),
                "derivCutoffE":(0,255,255),
                #"cutoff":(255,255,0),
                "onset":(40,40,40),
                #"beat":(0,80,80)
                }

WIDTH = 1000
HEIGHT = 801
BEAT_AREA_WIDTH = 200
BEAT_CIRCLE_RADIUS = HEIGHT / len(PLOT_BANDS) / 3
XINCR = 2
LOG_SCALE = True
PLOT = True



if __name__ == "__main__":
  pygame.init()
  display = pygame.display.set_mode((WIDTH, HEIGHT))
  display.fill((0,0,0))

  aa = AudioAnalyzer()
  aa.start()
  fb = FindBeats(NUM_BANDS)

  panelHeight = HEIGHT/len(PLOT_BANDS)
  lastCalcBeatsResult = None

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
  
    # do the FFT and convert the energies to itensities on a log scale
    rawData = aa.calcFFT()#window="hann")
    
    if WINDOW is None:
      freqs, energies = aa.getEnergies(numBands=NUM_BANDS, logScale=LOG_SCALE)
      intensities = numpy.log10(energies) / 7
      intensities[intensities<0] = 0
    else:
      numpy.set_printoptions(precision=2, suppress=True, linewidth=200)


#      for window, func in [#([1], numpy.sum),
#                           #([0,1,0], numpy.sum),
#                           #([0,0,1,0,0], numpy.sum),
#                           ([0.5,1,0.5], numpy.prod),
#                           ]:
      totalBands = NUM_BANDS*len(WINDOW)
      freqs, energies = aa.getEnergiesWindowed(WINDOW, WINDOW_FUNC, numBands=totalBands, logScale=LOG_SCALE)
      freqs = numpy.array([freqs[i] for i in range(len(WINDOW)/2,totalBands,len(WINDOW))])
      energies = numpy.array([energies[i] for i in range(len(WINDOW)/2,totalBands,len(WINDOW))])

        #print " ".join(["%8.1f"%x for x in numpy.concatenate((freqs,energies))])
      #print

      intensities = numpy.log10(energies) / 15
      intensities[intensities<0] = 0


      #print " ".join(["%.3f"%i for i in intensities])
      #print
      
    #calcBeatsResult = fb.calcBeats1(intensities, 0.2)
    calcBeatsResult = fb.calcBeats2(intensities, 3, minOnsets=MIN_ONSETS, onsetCheck=ONSET_CHECK)

    # plot the params over time
    if PLOT:
      if lastCalcBeatsResult is not None:
        for panelNum, band in enumerate(PLOT_BANDS):
          #print calcBeatsResult[band]
          for param, color in PARAM_COLORS.items():
            pygame.draw.line(display, color, (x-XINCR,panelHeight*(panelNum+1) - lastCalcBeatsResult[band][param]*panelHeight),
                               (x,panelHeight*(panelNum+1) - calcBeatsResult[band][param]*panelHeight))
          beatIntensity = calcBeatsResult[band]["beat"]
          pygame.draw.circle(display, (255*beatIntensity,0,0), (WIDTH-BEAT_AREA_WIDTH/2, int(panelHeight*(panelNum+0.5))), BEAT_CIRCLE_RADIUS)
        #print
    
      pygame.display.flip()
      x += XINCR
      if x >= WIDTH - BEAT_AREA_WIDTH:
        x = XINCR
        display.fill((0,0,0))

    lastCalcBeatsResult = calcBeatsResult

