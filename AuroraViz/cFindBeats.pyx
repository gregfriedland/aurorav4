import numpy as np
cimport numpy as np
cimport cython
import scipy
import time
import sys

#from AuroraViz.AudioInput import AudioInput

class FindBeatData(object):
  def __init__(self, frameSize, numBands, onsetHistSize, meanHistSize):
    self.fftData = np.zeros(frameSize/2+1, np.float32)
    self.energies = np.zeros(numBands, np.float32)
    self.meanEs, self.meanEsIndex = np.zeros((meanHistSize, numBands), np.float32), 0
    self.onsets, self.onsetsIndex = np.zeros((onsetHistSize, numBands), np.uint8), 0

    self.newMeanEs = np.zeros(numBands,np.float32)
    self.fluxEs = np.zeros(numBands,np.float32)
    self.fluxCutoffEs = np.zeros(numBands,np.float32)

    self.hasRecentOnsets = np.zeros(numBands, np.uint8)

    self.movVar = np.zeros(numBands,np.float32)
    self.movMean = np.zeros(numBands,np.float32)

    self.freqs = np.zeros(numBands,np.int)
    self.beats = np.zeros(numBands,np.uint8)

    self.lastBeatTimes = np.zeros(numBands, np.float32)


  def __getitem__(self, attr):
    if attr == "energy":
      return self.energies
    elif attr == "meanE":
      return self.newMeanEs
    elif attr == "onset":
      return self.onsets[self.onsetsIndex,:]
    elif attr in ["derivE", "fluxE"]:
      return self.fluxEs
    elif attr in ["derivCutoffE", "fluxCutoffE"]:
      return self.fluxCutoffEs
    elif attr in ["freq"]:
      return self.freqs
    elif attr in ["beat"]:
      return self.beats
    else:
      raise ValueError("Invalid attribute")


class FindBeats(object):
  def __init__(self, params):
    self.params = params
#    self.audioInput = audioInput

    self.d = FindBeatData(self.params.frameSize, self.params.numCalcBands,
                      self.params.onsetWait, self.params.derivDist)
    self.groupD = FindBeatData(self.params.frameSize, self.params.numGroupBands,
                        self.params.onsetWait, self.params.derivDist)

    self._loadBandMap()
  
  
  def _loadBandMap(self):
    nf = self.params.frameSize/2+1
    ncb = self.params.numCalcBands
    
    if not self.params.logScale:
      bandWidth = int(np.ceil(float(nf)/ncb))
      self.bandCounts = []
      for b in range(ncb):
          self.bandCounts.append(bandWidth)
    else:
      # logbandwidth = log2(1024)/20 = 10/20 = 1/2
      # 2^0.5 = 1.4, 2^1=2, 2^1.5=2.8, 2^2=4
      logBandWidth = np.log2(nf) / ncb

      # create array of size ncb with number of frames per band in each entry
      bandCounts = np.power(2,logBandWidth*np.arange(ncb))
      bandCounts = bandCounts.astype(np.int32)
      bandCounts = bandCounts * nf / bandCounts.sum()
      bandCounts[bandCounts==0] = 1
      diff = bandCounts.sum() - nf
      assert(diff >= 0)
      bandCounts[-diff:] -= 1
      self.bandCounts = bandCounts
    
    calcBands = np.arange(self.params.numCalcBands,dtype=np.int32)
    self.bandMap = np.repeat(calcBands, self.bandCounts)
    
    
  def _getFreqs(self):
    # numpy.fft.rfftfreq is not in numpy v1.7 or previously
    fftFreqs = scipy.fftpack.rfftfreq(self.params.frameSize, 1.0/self.params.sampleRate)
    fftFreqs = fftFreqs.take([0]+range(1,len(fftFreqs),2))

    freqs = np.zeros(self.params.numCalcBands, np.int)
    for b in range(self.params.numCalcBands):
      finds = np.where(self.bandMap == b)
      freqs[b] = np.median(fftFreqs[finds])
      
    self.d.freqs = freqs
    

  def findBeats(self, data):
    sys.stdout.flush()
    self._calcFFT(data)
    self._getEnergies()
    self._findOnsets()
    self._findBeats(self.d["onset"], self.d.lastBeatTimes, self.d.beats)
    self._groupResults()
    self._findBeats(self.groupD["onset"], self.groupD.lastBeatTimes,
                    self.groupD.beats)
  
    return self.groupD, self.d
  
    
  def _calcFFT(self, data):
    cdef np.ndarray[np.complex64_t, ndim=1] fftOut = np.fft.rfft(data).astype(np.complex64)
    cdef np.ndarray[np.float32_t, ndim=1] fftData = self.d.fftData
    
    cdef int i
    cdef int fs2 = self.params.frameSize ** 2
    for i in range(len(fftData)):
      fftData[i] = (fftOut[i].real**2 + fftOut[i].imag**2) / fs2

      
  def _getEnergies(self):
    cdef np.ndarray[np.float32_t, ndim=1] fftData = self.d.fftData
    cdef np.ndarray[np.float32_t, ndim=1] energies = self.d.energies
    cdef np.ndarray[np.int32_t, ndim=1] bandMap = self.bandMap
    cdef np.ndarray[np.int32_t, ndim=1] bandCounts = self.bandCounts
    cdef int b,c

    for fi in range(len(fftData)):
      b = bandMap[fi]
      c = bandCounts[b]
      energies[b] += fftData[fi] / c

    
  def _findOnsets(self):
    cdef int ncb = self.params.numCalcBands
    cdef int b, h
  
    cdef np.ndarray[np.float32_t, ndim=1] energies = self.d.energies
    cdef np.ndarray[np.float32_t, ndim=1] lastMeanEs = self.d.meanEs[self.d.meanEsIndex,:]
    cdef np.ndarray[np.uint8_t, ndim=2] onsets = self.d.onsets
    
    # use moving average to find the new mean energies
    cdef float meanWindow = self.params.avgWindow
    cdef np.ndarray[np.float32_t, ndim=1] newMeanEs = self.d.newMeanEs
    for b in range(ncb):
      newMeanEs[b] = lastMeanEs[b] + (energies[b] + lastMeanEs[b]) / meanWindow

    # calculate the instantaneous change in mean energies
    cdef np.ndarray[np.float32_t, ndim=2] allMeanEs = self.d.meanEs
    cdef np.ndarray[np.float32_t, ndim=1] fluxEs = self.d.fluxEs
    for b in range(ncb):
       for h in range(allMeanEs.shape[0]):
         fluxEs[b] += newMeanEs[b] - allMeanEs[h,b]
       if fluxEs[b] < 0:
         fluxEs[b] = 0

    # add the newMeanEs to the history
    self.d.meanEsIndex = (self.d.meanEsIndex + 1) % self.d.meanEs.shape[0]
    allMeanEs[self.d.meanEsIndex,:] = newMeanEs

    # if an onset has occurred recently, don't record this flux
    cdef np.ndarray[np.uint8_t, ndim=1] hasRecentOnsets
    if self.params.onsetWait > 0:
      hasRecentOnsets = self.d.hasRecentOnsets
      
      for b in range(ncb):
        for h in range(onsets.shape[0]):
          hasRecentOnsets[b] = onsets[h,b] or hasRecentOnsets[b]
        if hasRecentOnsets[b]:
          fluxEs[b] = 0

    # get the moving standard deviation of the flux energies
    cdef float a = 1-self.params.stdAlpha
    cdef np.ndarray[np.float32_t, ndim=1] fluxCutoffEs = self.d.fluxCutoffEs
    cdef np.ndarray[np.float32_t, ndim=1] movVar = self.d.movVar
    cdef np.ndarray[np.float32_t, ndim=1] movMean = self.d.movMean
    cdef float diff, incr, stdFluxE
    cdef float sensitivity = self.params.sensitivity

    self.d.onsetsIndex = (self.d.onsetsIndex + 1) % self.d.onsets.shape[0]
    cdef int onsetsIndex = self.d.onsetsIndex

    for b in range(ncb):
      diff = fluxEs[b] - movMean[b]
      incr = (1 - a) * diff
      movMean[b] += incr
      movVar[b] = a * (movVar[b] + diff * incr)
      stdFluxE = np.sqrt(movVar[b])

      fluxCutoffEs[b] = sensitivity * stdFluxE
      onsets[onsetsIndex,b] = fluxEs[b] > fluxCutoffEs[b]


  def _findBeats(self, np.ndarray[np.uint8_t, ndim=1] onsets,
                 np.ndarray[np.float32_t, ndim=1] lastBeatTimes,
                 np.ndarray[np.uint8_t, ndim=1] beats):
    #cdef np.ndarray[np.uint8_t, ndim=1] beats = self.d.beats

    cdef float currTime = time.time(), timeDiff
    cdef int b
    cdef int holding, waiting, enoughOnsets
    cdef float holdTime = self.params.beatHoldTime
    cdef float waitTime = self.params.beatWaitTime
    cdef int minOnsets = self.params.minOnsetsOut
  
    # count total onsets
    cdef int numOnsets = 0
    for b in range(len(onsets)):
      numOnsets += onsets[b]
    
    for b in range(len(onsets)):
      timeDiff = currTime - lastBeatTimes[b]
      holding = timeDiff <= holdTime
      waiting = timeDiff > holdTime and timeDiff <= waitTime

      enoughOnsets = onsets[b] and (numOnsets >= minOnsets)

      if holding:
        beats[b] = True
      elif waiting:
        beats[b] = False
      elif enoughOnsets:
        beats[b] = True
        lastBeatTimes[b] = currTime
      else:
        beats[b] = False


  def _groupResults(self):
    cdef int ncb = self.params.numCalcBands
    cdef int ngb = self.params.numGroupBands
    if ncb == ngb: return self.d
    assert(ngb < ncb and ncb % ngb == 0)
    cdef int bandsPerGroup = ncb / ngb
    cdef gb, cb

    # create map of cb to gb
    cdef np.ndarray[np.int32_t, ndim=1] bandMap = np.repeat(np.arange(ngb,dtype=np.int32), bandsPerGroup)

    # count total onsets
    cdef np.ndarray[np.uint8_t, ndim=1] currOnsets = self.d.onsets[self.d.onsetsIndex,:]
    cdef int numOnsetsCalc = 0
    for cb in range(ncb):
      if currOnsets[cb]:
        numOnsetsCalc += 1

    # group onsets
    cdef np.ndarray[np.uint8_t, ndim=1] groupOnsets = np.zeros(ngb, np.uint8)
    cdef np.ndarray[np.int32_t, ndim=1] numGroupOnsets = np.zeros(ngb, np.int32)
    if numOnsetsCalc >= self.params.minOnsetsPreGroup:
      # count group onsets
      for cb in range(ncb):
        gb = bandMap[cb]
        numGroupOnsets[gb] += currOnsets[cb]
      
      for gb in range(ngb):
        groupOnsets[gb] = numGroupOnsets[gb] > self.params.minOnsetsGroup

    self.groupD.onsets[self.groupD.onsetsIndex,:] = groupOnsets


