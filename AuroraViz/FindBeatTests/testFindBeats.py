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

NUM_BANDS = 5
LOG_SCALE = True
PLOT_BANDS = [0,1,2,3,4]


if __name__ == "__main__":
  pygame.init()
  window = pygame.display.set_mode((WIDTH, HEIGHT))
  window.fill((0,0,0))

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
    rawData = aa.calcFFT(window="hann")
    freqs, energies = aa.getEnergies(numBands=NUM_BANDS, logScale=LOG_SCALE)
    intensities = numpy.log10(energies) / 7
    intensities[intensities<0] = 0
    #print " ".join(["%.3f"%i for i in intensities])
    
    calcBeatsResult = fb.calcBeats(intensities, 0.2)

    # plot the params over time
    if lastCalcBeatsResult is not None:
      for panelNum, band in enumerate(PLOT_BANDS):
        #print calcBeatsResult[band]["onset"], calcBeatsResult[band]["beat"],
        for param, color in PARAM_COLORS.items():
          pygame.draw.line(window, color, (x-XINCR,panelHeight*(panelNum+1) - lastCalcBeatsResult[band][param]*panelHeight),
                           (x,panelHeight*(panelNum+1) - calcBeatsResult[band][param]*panelHeight))
        beatIntensity = calcBeatsResult[band]["beat"]
        pygame.draw.circle(window, (255*beatIntensity,0,0), (WIDTH-BEAT_WIDTH/2, int(panelHeight*(panelNum+0.5))), BEAT_WIDTH/4)
      #print
  

    lastCalcBeatsResult = calcBeatsResult


    pygame.display.flip()
    x += XINCR
    if x >= WIDTH - BEAT_WIDTH:
      x = XINCR
      window.fill((0,0,0))
    
