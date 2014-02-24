

#from AuroraViz.AudioAnalyzer import AudioAnalyzer
#from AuroraViz.EMA import EMA
from AuroraViz.CircularBuffer import CircularBuffer2D
import time
import numpy

#FAST_MOVING_AVG_WINDOW_SIZE = 2
#SLOW_MOVING_AVG_WINDOW_SIZE = 3


def map(x, in_min, in_max, out_min, out_max):
  return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min

def constrain(val, low, hi):
  return min(max(low, val), hi)

def ema(prev, new, n):
  return prev + 1.0/n * (new - prev)



class FindBeats(object):
  def __init__(self, numBands, histSize=100, beatHoldTime=0.25, beatWaitTime=0.4,
               defaultSensitivity=4, avgWindow=3, derivDist=2, derivFunc=numpy.max):
    self.numBands = numBands
    self.beatHoldTime = beatHoldTime
    self.beatWaitTime = beatWaitTime
    self.avgWindow = avgWindow
    self.derivDist = derivDist
    self.derivFunc = derivFunc
    
    self.energies = CircularBuffer2D(histSize,numBands)
    self.meanEnergies = CircularBuffer2D(histSize,numBands)
    #self.madEnergies = [CircularBuffer(histSize) for b in range(numBands)]
    #self.cutoffEnergies = [CircularBuffer(histSize) for b in range(numBands)]
    
    self.derivEnergies = CircularBuffer2D(histSize, numBands)
    
    #self.bandSensitivities = numpy.zeros(numBands, numpy.bool) + defaultSensitivity
    self.lastBeatTimes = numpy.zeros(numBands, numpy.float)
    #self.beatIntensities = [0 for b in range(numBands)]
    self.onsets = numpy.zeros(numBands, numpy.bool)
    self.beats = numpy.zeros(numBands, numpy.bool)

  # sensitivity is float 0<->1
#  def setBandSensitivity(self, band, sensitivity):
#    self.bandSensitivity[band] = sensitivity


  # Find beats by looking for signals above a certain number of MADs from the median
#  def calcBeats1(self, energies, minOnsetEnergyDiff):
#    currentTime = time.time()
#    result = {}
#  
#    for band in range(self.numBands):
#      # get the moving avg of the energy
#      self.energies[band].append(energies[band])
#      slowMeanE = self.energies[band].ema(SLOW_MOVING_AVG_WINDOW_SIZE)
#      self.slowMeanEnergies[band].append(slowMeanE)
#      
#      madE = self.slowMeanEnergies[band].mad(20)
#      #self.madEnergies[band].append(madE)
#      #meanMadE = self.madEnergies[band].mean(FAST_MOVING_AVG_WINDOW_SIZE)
#      scale = self.bandSensitivities[band] # FIX
#      cutoffE = slowMeanE + max(scale * madE, minOnsetEnergyDiff)
#      self.cutoffEnergies[band].append(cutoffE)
#      meanCutoffE = self.cutoffEnergies[band].ema(SLOW_MOVING_AVG_WINDOW_SIZE)
#      
#      # the energy must be above the cutoff to be considered an onset
#      onset = slowMeanE - meanCutoffE - minOnsetEnergyDiff > 0
#
#      if currentTime - self.lastBeatTimes[band] <= self.beatHoldTime:
#        # hold the beat
#        self.beats[band] = True
#      elif currentTime - self.lastBeatTimes[band] < self.beatWaitTime:
#        # haven't waited long enough for the next beat
#        self.beats[band] = False
#      elif onset:
#        # beginning of a new beat
#        self.beats[band] = True
#        self.lastBeatTimes[band] = currentTime
#        #self.beatIntensities[band] = 1 #constrain(map(meanE - cutoff, MIN_CUTOFF_DIFF, 250, 0, 255), 0, 255);
#  
#      result[band] = {"energy":energies[band],
#                      "meanE":slowMeanE, "madE":madE, "scale":scale, "cutoff":meanCutoffE, # strategy #1
#                      "onset":onset, "beat":self.beats[band]}# "beatIntensity":self.beatIntensities[band]}
#    return result


  # Strategy #2: find the rate of change of the mean relative to a multiple of the rolling standard deviation
  # and allow requirement that multiple onsets occur at once
  # apply windowing to the spectral fluxes (will return 0 for edge bands)
  def calcBeats2(self, energies, scale, minOnsets=1, onsetCheck=None, window=None, windowFunc=None):
    # determine spectral fluxes of the moving avg of the energies
    self.energies.append(energies)
    emas = ema(self.meanEnergies.get(), energies, self.avgWindow)
    self.meanEnergies.append(emas)
    
    # the deriv is the sum of the differences in the window
    derivEs = numpy.zeros((self.numBands, self.derivDist))
    for d in range(self.derivDist):
      derivEs[:,d] = numpy.clip(self.meanEnergies.deriv(d+1), 0, numpy.inf)
    derivEs = self.derivFunc(derivEs, axis=1)
#    print derivEs[:15]
#    print
    #derivEs[derivEs<0] = 0
    self.derivEnergies.append(derivEs)

    # find onsets
    stdDerivEs = self.derivEnergies.std(80,-2)
    derivCutoffEs = scale * stdDerivEs
    self.onsets = derivEs > derivCutoffEs
    
    # then determine beats
    currentTime = time.time()
    holding = currentTime - self.lastBeatTimes <= self.beatHoldTime
    waiting = currentTime - self.lastBeatTimes <= self.beatWaitTime

    numOnsets = self.onsets.sum()
    if onsetCheck == "neighbor" and minOnsets > 1:
      # 3: ooo111011ooo & oo110110oooo & oooo011101o = ooo010000ooo
      # 2: oo111011oo & o110110ooo = oo110010oo
      before, after = minOnsets/2, minOnsets-minOnsets/2-1
      onsetsPad = numpy.pad(self.onsets, (minOnsets, minOnsets), 'constant', constant_values=(0,0))
      
      enoughOnsets = numpy.roll(onsetsPad, -before)
      for i in range(-before+1, after+1):
        enoughOnsets = enoughOnsets & numpy.roll(onsetsPad, i)
      enoughOnsets = enoughOnsets[minOnsets:-minOnsets]
    else:
      enoughOnsets = self.onsets & (numOnsets >= minOnsets)
  
    self.beats[:] = False
    self.beats[holding] = True
    self.beats[~holding & waiting] = False
    self.beats[~holding & ~waiting & enoughOnsets] = True
    self.lastBeatTimes[~holding & ~waiting & enoughOnsets] = currentTime
    
#    print "onsets ", self.onsets.astype(int)[:15]
#    print "holding", holding.astype(int)[:15]
#    print "waiting", waiting.astype(int)[:15]
#    print "eOnsets", enoughOnsets.astype(int)[:15]
#    print "beats  ", self.beats.astype(int)[:15]
#    print "time   ", (self.lastBeatTimes[:15]*1000).astype(int)%1000
#    print

#    for band in range(self.numBands):
#      if currentTime - self.lastBeatTimes[band] <= self.beatHoldTime:
#        # hold the beat
#        self.beats[band] = True
#      elif currentTime - self.lastBeatTimes[band] < self.beatWaitTime:
#        # haven't waited long enough for the next beat
#        self.beats[band] = False
#      elif self.onsets[band]:
#        # this band and potentially others had an onset
#        if onsetCheck == "neighbor":
#          start = band - minOnsets/2
#          numOnsets = self.onsets[start:start+minOnsets].sum()
#        else:
#          numOnsets = self.onsets.sum()
#
#        if numOnsets >= minOnsets:
#          # beginning of a new beat
#          self.beats[band] = True
#          self.lastBeatTimes[band] = currentTime

    result = {}
    for band in range(self.numBands):
      result[band] = {"energy":energies[band], "meanE":emas[band],
        "derivE":derivEs[band], "derivCutoffE": derivCutoffEs[band],
        "onset":self.onsets[band], "beat":self.beats[band]}

    return result



  # get the intensity of the beat as it decays from the max value over the onset hold time
  def getBeatRecentness(band):
    currentTime = time.time()
    return constrain(map(currentTime - self.lastBeatTimes[band], 0, self.beatHoldTime, 1.0, 0.0), 0.0, 1.0)

