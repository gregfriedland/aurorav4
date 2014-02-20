import sys, time, numpy
import pygame
from AuroraViz.AudioAnalyzer import AudioAnalyzer

RED = (255,0,0)
GREEN = (0,255,0)
WIDTH = 1000
HEIGHT = 481
XINCR = 2
PCA_CUTOFF = 0.1

if __name__ == "__main__":
  pygame.init()
  window = pygame.display.set_mode((WIDTH, HEIGHT))
  window.fill((0,0,0))

  numBands = 5
  logScale = True
  bands = [0,2,4]

  aa = AudioAnalyzer()
  aa.start()
  rawData = aa.calcFFT()
  freqs, energies = aa.getEnergies(numBands=numBands, logScale=logScale)
  print "Frequencies: " + " ".join(["%.0f" % f for f in freqs])

  panelHeight = HEIGHT/len(bands)
  lastIntensities = None
  lastPCAVals = None
  x = 0
  pause = False
  
  while True:
    events = pygame.event.get()
    if pygame.KEYUP in [event.type for event in events]: pause = False
    if pygame.KEYDOWN in [event.type for event in events]: pause = True
    if pause: continue
  
    # do the FFT and convert the energies to itensities on a log scale
    rawData = aa.calcFFT()
    freqs, energies = aa.getEnergies(numBands=numBands, logScale=logScale)
    intensities = numpy.log10(energies) / 10
    intensities[intensities<0] = 0
    
    pcaCoefs, pcaVals = aa.calcPCA(3)
    if pcaCoefs is not None:
      #print "PCA coefs: " + " ".join(["%.2f"%i for i in pcaCoefs])
      #print "PCA vals: " + " ".join(["%.2f"%i for i in pcaVals])
      pcaVals = numpy.log10(numpy.abs(pcaVals)) / 10
      pcaVals[pcaVals<0] = 0
      
      if lastPCAVals is not None:
        for i in range(3):
          if pcaCoefs[i] < PCA_CUTOFF: continue
          pygame.draw.line(window, GREEN, (x-XINCR,panelHeight*(i+1) - lastPCAVals[i]*panelHeight),
                                          (x,panelHeight*(i+1) - pcaVals[i]*panelHeight))
      lastPCAVals = pcaVals
    
    # plot the itensities over time
    #print " ".join(["%.3f"%i for i in intensities])
    if lastIntensities is not None:
      for i, band in enumerate(bands):
        pygame.draw.line(window, RED, (x-XINCR,panelHeight*(i+1) - lastIntensities[band]*panelHeight),
                                      (x,panelHeight*(i+1) - intensities[band]*panelHeight))
    lastIntensities = intensities

    pygame.display.flip()
    x += XINCR
    if x >= WIDTH:
      x = XINCR
      window.fill((0,0,0))
    

#    pygame.draw.circle(window, (255*intensities[0],0,0), (128,360), 50)
#    pygame.draw.circle(window, (0, 255*intensities[2],0), (2*128,360), 50)
#    pygame.draw.circle(window, (0, 0, 255*intensities[4]), (3*128,360), 50)

