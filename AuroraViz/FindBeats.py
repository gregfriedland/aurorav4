

#from AuroraViz.AudioAnalyzer import AudioAnalyzer
from AuroraViz.EMA import EMA
from AuroraViz.CircularBuffer import CircularBuffer
import time


MOVING_AVG_WINDOW_SIZE = 5
MIN_CUTOFF_DIFF = 50


def map(x, in_min, in_max, out_min, out_max):
  return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min

def constrain(val, low, hi):
  return min(max(low, val), hi)


class FindBeats(object):
  def __init__(self, numBands, histSize=10, beatHoldTime=0.25, beatWaitTime=0.4):
    #self.aa = AudioAnalyzer(frameSize=frameSize, sampleRate=sampleRate)
    self.numBands = numBands
    self.beatHoldTime = beatHoldTime
    self.beatWaitTime = beatWaitTime
    
    self.energiesEMA = [EMA(histSize) for b in range(numBands)]
    self.meanEnergies = [CircularBuffer(histSize) for b in range(numBands)]
    
    self.bandSensitivities = [1.0 for b in range(numBands)]
    self.lastBeatTimes = [0 for b in range(numBands)]
    self.beats = [False for b in range(numBands)]
    self.beatIntensities = [0 for b in range(numBands)]


  # sensitivity is float 0<->1
  def setBandSensitivity(self, band, sensitivity):
    self.bandSensitivity[band] = sensitivity


  # Find beats by looking for signals above a certain number of MADs from the median
  def calcBeats(self, energies):
    currentTime = time.time()
    result = {}
  
    for band in range(self.numBands):
      meanE = self.energiesEMA[band].add(energies[band])
      scale = 10 - self.bandSensitivities[band] # FIX
      
      # get the moving avg of the energy
      #index = self.energies[band].getIndex()
      #meanE = self.energies[band].mean(index-MOVING_AVG_WINDOW_SIZE, index)
      #meanE = self.energiesEMA[band].get()
      self.meanEnergies[band].append(meanE)
      
      # use the median and the MAD (median absoulate deviation) to compute the cutoff
      # since these are robust metrics
      medianE = self.meanEnergies[band].median()
      madE = self.meanEnergies[band].mad()
      
      cutoff = medianE + scale * madE
      
      # the energy must be at least a small amount above the cutoff to be considered an onset
      onset = meanE - cutoff >= MIN_CUTOFF_DIFF
      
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
  
      result[band] = {"energy":energies[band], "meanE":meanE, "medianE":medianE, "madE":madE,
                      "scale":scale, "cutoff":cutoff, "onset":onset, "beat":self.beats[band],
                      "beatIntensity":self.beatIntensities[band]}
    return result


  # get the intensity of the beat as it decays from the max value over the onset hold time
  def getBeatRecentness(band):
    currentTime = time.time()
    return constrain(map(currentTime - self.lastBeatTimes[band], 0, self.beatHoldTime, 1.0, 0.0), 0.0, 1.0)

