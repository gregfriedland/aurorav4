import numpy as np
cimport numpy as np
cimport cython

from AuroraViz.AudioInput import AudioInput


class cFindBeats(object):
  def __init__(self, params):
    self.params = params
    self.audioInput = AudioInput(params.frameSize, params.sampleRate, params.bundleSize):
    self.fftData = np.zeros(params.frameSize/2+1, np.float32)

    self.meanEs, self.meanEsIndex = np.zeros((self.params.derivDist, params.numCalcBands), np.float32), 0
    #self.onsets = CircularBuffer2D(self.params.onsetWait, params.numCalcBands)

    self.results = {}
    self.results["energies"] = np.zeros(params.numCalcBands, np.float32)
    
    self._loadBandMap()
    
  def _loadBandMap(self):
    nf = self.audioInput.frameSize/2+1
    ncb = self.params.numCalcBands
    
    if not self.params.logScale:
      bandWidth = int(numpy.ceil(float(nf)/ncb))
      self.bandCounts = []
      for b in range(ncb):
          self.bandCounts.append(bandWidth)
    else:
      # logbandwidth = log2(1024)/20 = 10/20 = 1/2
      # 2^0.5 = 1.4, 2^1=2, 2^1.5=2.8, 2^2=4
      logBandWidth = np.log2(n) / ncb

      bandCounts = np.power(2,logBandWidth*np.arange(ncb))
      bandCounts = bandCounts.astype(np.int32)
      bandCounts[bandCounts==0] = 1
      bandCounts = bandCounts / bandCounts.sum() * nf
      print bandCounts
      self.bandCounts = bandCounts
    
    self.bandMap = np.repeat(np.arange(self.params.numCalcBands,np.int32), self.bandCounts)
    
    
  def findBeats(self):
    data = self.audioInput.get()
    self._calcFFT(data)
    self._getEnergies()
    self._findOnsets()
    
    
  def _calcFFT(self, data):
    cdef np.ndarray[np.complex64_t, ndim=1] fftOut = np.fft.rfft(data)
    #cdef np.ndarray[np.float32_t, ndim=1] real = np.real(fftData)
    cdef np.ndarray[np.float32_t, ndim=1] fftData = self.fftData
    
    cdef i
    cdef fs2 = self.audioInput.frameSize ** 2
    for i in range(len(fftData)):
      fftData[i] = (fftOut[i].real**2 + fftOut[i].imag**2) / fs2

      
  def _getEnergies(self):
    cdef np.ndarray[np.float32_t, ndim=1] fftData = self.fftData
    cdef np.ndarray[np.float32_t, ndim=1] energies = self.results["energies"]
    cdef np.ndarray[np.int32_t, ndim=1] bandMap = self.bandMap
    cdef np.ndarray[np.int32_t, ndim=1] bandCount = self.bandCount
    
    for fi in range(len(self.fftData)):
      cdef b = bandMap[fi]
      cdef c = bandCount[b]
      energies[ei] += fftData[fi] / c

    
  def _findOnsets(self):
    cdef np.ndarray[np.float32_t, ndim=1] energies = self.results["energies"]
    cdef np.ndarray[np.float32_t, ndim=1] lastMeanEs = self.meanEs[self.meanEsIndex]
    
    newMeanEs = meanEs + (energies - lastMeanEs) / self.params.avgWindow