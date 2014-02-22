import sys, time, numpy
import pygame
from AuroraViz.AudioAnalyzer import AudioAnalyzer
from AuroraViz.FindBeats import FindBeats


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
BEAT_WIDTH = 200
XINCR = 2

USE_WINDOW = True
NUM_BANDS = 5
LOG_SCALE = True
PLOT_BANDS = [0,2,4]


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
    
    if not USE_WINDOW:
      freqs, energies = aa.getEnergies(numBands=NUM_BANDS, logScale=LOG_SCALE)
    else:
      numpy.set_printoptions(precision=2, suppress=True, linewidth=200)

      inner = lambda x: numpy.prod(x[1:-1])

      for window, func in [#([1], numpy.sum),
                           #([0,1,0], numpy.sum),
                           #([0,0,1,0,0], numpy.sum),
                           ([0.5,1,0.5], numpy.prod),
                           #([1,1,1,1,1]), inner)
                           ]:
        totalBands = NUM_BANDS*len(window)
        freqs, energies = aa.getEnergiesWindowed(window, func, numBands=totalBands, logScale=LOG_SCALE)
        freqs = numpy.array([freqs[i] for i in range(len(window)/2,totalBands,len(window))])
        energies = numpy.array([energies[i] for i in range(len(window)/2,totalBands,len(window))])

        #print " ".join(["%8.1f"%x for x in numpy.concatenate((freqs,energies))])
      #print

        intensities = numpy.log10(energies) / 15
        intensities[intensities<0] = 0


      #print " ".join(["%.3f"%i for i in intensities])
      #print
      
    #calcBeatsResult = fb.calcBeats1(intensities, 0.2)
    #calcBeatsResult = fb.calcBeats2(intensities, 3)
    calcBeatsResult = fb.calcBeats2(intensities, 3, minOnsetsForBeat=2)

    # plot the params over time
    if lastCalcBeatsResult is not None:
      for panelNum, band in enumerate(PLOT_BANDS):
        #print calcBeatsResult[band]
        for param, color in PARAM_COLORS.items():
          pygame.draw.line(display, color, (x-XINCR,panelHeight*(panelNum+1) - lastCalcBeatsResult[band][param]*panelHeight),
                           (x,panelHeight*(panelNum+1) - calcBeatsResult[band][param]*panelHeight))
        beatIntensity = calcBeatsResult[band]["beat"]
        pygame.draw.circle(display, (255*beatIntensity,0,0), (WIDTH-BEAT_WIDTH/2, int(panelHeight*(panelNum+0.5))), BEAT_WIDTH/4)
      #print
  

    lastCalcBeatsResult = calcBeatsResult


    pygame.display.flip()
    x += XINCR
    if x >= WIDTH - BEAT_WIDTH:
      x = XINCR
      display.fill((0,0,0))
    
