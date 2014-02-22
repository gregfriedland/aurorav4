

#from AuroraViz.AudioAnalyzer import AudioAnalyzer
#from AuroraViz.EMA import EMA
from AuroraViz.CircularBuffer import CircularBuffer
import time
import numpy

#FAST_MOVING_AVG_WINDOW_SIZE = 2
SLOW_MOVING_AVG_WINDOW_SIZE = 3


def map(x, in_min, in_max, out_min, out_max):
  return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min

def constrain(val, low, hi):
  return min(max(low, val), hi)


class FindBeats(object):
  def __init__(self, numBands, histSize=100, beatHoldTime=0.25, beatWaitTime=0.4, defaultSensitivity=4):
    self.numBands = numBands
    self.beatHoldTime = beatHoldTime
    self.beatWaitTime = beatWaitTime
    
    self.energies = [CircularBuffer(histSize) for b in range(numBands)]
    self.slowMeanEnergies = [CircularBuffer(histSize) for b in range(numBands)]
    self.madEnergies = [CircularBuffer(histSize) for b in range(numBands)]
    self.cutoffEnergies = [CircularBuffer(histSize) for b in range(numBands)]
    
    self.derivEnergies = [CircularBuffer(histSize) for b in range(numBands)]
    
    self.bandSensitivities = [defaultSensitivity for b in range(numBands)]
    self.lastBeatTimes = [0 for b in range(numBands)]
    self.beats = [False for b in range(numBands)]
    self.beatIntensities = [0 for b in range(numBands)]
    self.onsets = numpy.zeros(numBands, numpy.bool)

  # sensitivity is float 0<->1
  def setBandSensitivity(self, band, sensitivity):
    self.bandSensitivity[band] = sensitivity


  # Find beats by looking for signals above a certain number of MADs from the median
  def calcBeats1(self, energies, minOnsetEnergyDiff):
    currentTime = time.time()
    result = {}
  
    for band in range(self.numBands):
      # get the moving avg of the energy
      self.energies[band].append(energies[band])
      slowMeanE = self.energies[band].ema(SLOW_MOVING_AVG_WINDOW_SIZE)
      self.slowMeanEnergies[band].append(slowMeanE)
      
      madE = self.slowMeanEnergies[band].mad(20)
      #self.madEnergies[band].append(madE)
      #meanMadE = self.madEnergies[band].mean(FAST_MOVING_AVG_WINDOW_SIZE)
      scale = self.bandSensitivities[band] # FIX
      cutoffE = slowMeanE + max(scale * madE, minOnsetEnergyDiff)
      self.cutoffEnergies[band].append(cutoffE)
      meanCutoffE = self.cutoffEnergies[band].ema(SLOW_MOVING_AVG_WINDOW_SIZE)
      

      # the energy must be above the cutoff to be considered an onset
      onset = slowMeanE - meanCutoffE - minOnsetEnergyDiff > 0


      if currentTime - self.lastBeatTimes[band] <= self.beatHoldTime:
        # hold the beat
        self.beats[band] = True
      elif currentTime - self.lastBeatTimes[band] < self.beatWaitTime:
        # haven't waited long enough for the next beat
        self.beats[band] = False
      elif onset:
        # beginning of a new beat
        self.beats[band] = True
        self.lastBeatTimes[band] = currentTime
        self.beatIntensities[band] = 1 #constrain(map(meanE - cutoff, MIN_CUTOFF_DIFF, 250, 0, 255), 0, 255);
  
      result[band] = {"energy":energies[band],
                      "meanE":slowMeanE, "madE":madE, "scale":scale, "cutoff":meanCutoffE, # strategy #1
                      "onset":onset, "beat":self.beats[band], "beatIntensity":self.beatIntensities[band]}
    return result


  # Strategy #2: find the rate of change of the mean relative to a multiple of the rolling standard deviation
  def calcBeats2(self, energies, scale):
    currentTime = time.time()
    result = {}
    
    for band in range(self.numBands):
      # get the moving avg of the energy
      self.energies[band].append(energies[band])
      slowMeanE = self.energies[band].ema(SLOW_MOVING_AVG_WINDOW_SIZE)
      self.slowMeanEnergies[band].append(slowMeanE)
      
      derivE = max(0, self.slowMeanEnergies[band].deriv(2))

      self.derivEnergies[band].append(derivE)
      stdDerivE = self.derivEnergies[band].mstd(80,-2)
      derivCutoffE = scale * stdDerivE
      
      
      # the energy must be above the cutoff to be considered an onset
      self.onsets[band] = derivE > derivCutoffE
      
      if currentTime - self.lastBeatTimes[band] <= self.beatHoldTime:
        # hold the beat
        self.beats[band] = True
      elif currentTime - self.lastBeatTimes[band] < self.beatWaitTime:
        # haven't waited long enough for the next beat
        self.beats[band] = False
      elif self.onsets[band]:
        # beginning of a new beat
        self.beats[band] = True
        self.lastBeatTimes[band] = currentTime
        self.beatIntensities[band] = 1 #constrain(map(meanE - cutoff, MIN_CUTOFF_DIFF, 250, 0, 255), 0, 255);
      
      result[band] = {"energy":energies[band], "meanE":slowMeanE,
        "derivE": derivE, "derivCutoffE": derivCutoffE,
        "onset":self.onsets[band], "beat":self.beats[band], "beatIntensity":self.beatIntensities[band]}
    return result


  # Strategy #3: like #2 but only start a beat when two onsets occur simultaneously
  def calcBeats3(self, energies, scale):
    currentTime = time.time()
    result = {}
    
    # first determine onsets
    for band in range(self.numBands):
      # get the moving avg of the energy
      self.energies[band].append(energies[band])
      slowMeanE = self.energies[band].ema(SLOW_MOVING_AVG_WINDOW_SIZE)
      self.slowMeanEnergies[band].append(slowMeanE)
      
      derivE = max(0, self.slowMeanEnergies[band].deriv(2))
      
      self.derivEnergies[band].append(derivE)
      stdDerivE = self.derivEnergies[band].mstd(80,-2)
      derivCutoffE = scale * stdDerivE
      
      
      # the energy must be above the cutoff to be considered an onset
      self.onsets[band] = derivE > derivCutoffE

      result[band] = {"energy":energies[band], "meanE":slowMeanE,
                      "derivE": derivE, "derivCutoffE": derivCutoffE,
                      "onset":self.onsets[band], "beatIntensity":self.beatIntensities[band]}

    # then determine beats
    for band in range(self.numBands):
      if currentTime - self.lastBeatTimes[band] <= self.beatHoldTime:
        # hold the beat
        self.beats[band] = True
      elif currentTime - self.lastBeatTimes[band] < self.beatWaitTime:
        # haven't waited long enough for the next beat
        self.beats[band] = False
      elif self.onsets[band]:
        # make sure another band has an onset as well
        if len([o for o in self.onsets if o]) == 1: continue
      
        # beginning of a new beat
        self.beats[band] = True
        self.lastBeatTimes[band] = currentTime
        self.beatIntensities[band] = 1 #constrain(map(meanE - cutoff, MIN_CUTOFF_DIFF, 250, 0, 255), 0, 255);
      
      result[band].update({"beat":self.beats[band]})
    return result



  # get the intensity of the beat as it decays from the max value over the onset hold time
  def getBeatRecentness(band):
    currentTime = time.time()
    return constrain(map(currentTime - self.lastBeatTimes[band], 0, self.beatHoldTime, 1.0, 0.0), 0.0, 1.0)

