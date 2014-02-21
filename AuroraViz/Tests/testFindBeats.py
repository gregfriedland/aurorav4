import sys, time, numpy
import pygame
from AuroraViz.AudioAnalyzer import AudioAnalyzer
from AuroraViz.FindBeats import FindBeats


PARAM_COLORS = {"energy":(64,0,0), "meanE":(255,0,0), "medianE":(0,255,0),
                "cutoff":(255,255,0), "onset":(255,255,255), "beat":(0,255,255)}
WIDTH = 1000
HEIGHT = 801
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
    rawData = aa.calcFFT()
    freqs, energies = aa.getEnergies(numBands=NUM_BANDS, logScale=LOG_SCALE)
    intensities = numpy.log10(energies) / 10
    intensities[intensities<0] = 0
    #print " ".join(["%.3f"%i for i in intensities])
    
    calcBeatsResult = fb.calcBeats(intensities)

    # plot the params over time
    if lastCalcBeatsResult is not None:
      for panelNum, band in enumerate(PLOT_BANDS):
        for param, color in PARAM_COLORS.items():
          pygame.draw.line(window, color, (x-XINCR,panelHeight*(panelNum+1) - lastCalcBeatsResult[band][param]*panelHeight),
                           (x,panelHeight*(panelNum+1) - calcBeatsResult[band][param]*panelHeight))

    lastCalcBeatsResult = calcBeatsResult

    pygame.display.flip()
    x += XINCR
    if x >= WIDTH:
      x = XINCR
      window.fill((0,0,0))
    
