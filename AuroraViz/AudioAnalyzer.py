import pyaudio
import numpy
import scipy
import time
from sklearn.decomposition import PCA
import pandas


def chunks(l, n):
  """ Yield successive n-sized chunks from l.
    """
  for i in xrange(0, len(l), n):
    yield l[i:i+n]



class AudioAnalyzer(object):
  def __init__(self, frameSize=1024, sampleRate=44100, energyHistSize=50):
    self.stream = None
    self.streamData = None
    self.frameSize = frameSize
    self.sampleRate = sampleRate
  
    self.energyHistSize = energyHistSize
    self.energyHist = numpy.zeros((frameSize/2+1, energyHistSize), numpy.float) * numpy.nan # (bands, time)
    self.energyHistIndex = 0
  
  
  def start(self):
    p = pyaudio.PyAudio()
    self.stream = p.open(format=pyaudio.paInt16,channels=1,rate=self.sampleRate,input=True,frames_per_buffer=self.frameSize,
                         stream_callback=lambda id,fc,ti,f: self.callback(id,fc,ti,f))
  
  
  def callback(self, in_data, frame_count, time_info, flags):
    if flags != 0:
      if flags & pyaudio.paInputOverflow:   print "Input Overflow"
      if flags & pyaudio.paInputUnderflow:  print "Input Underflow"
      if flags & pyaudio.paOutputOverflow:  print "Output Overflow"
      if flags & pyaudio.paOutputUnderflow: print "Output Underflow"
      if flags & pyaudio.paPrimingOutput:   print "Priming Output"
    
    self.streamData = numpy.fromstring(in_data,dtype=numpy.int16)
    
    return (self.streamData, pyaudio.paContinue)
  
  
  def stop(self):
    self.stream.close()
  
  
  def hasNewData(self):
    return self.streamData is not None
  
  
  def calcFFT(self, window=None):
    while not self.hasNewData(): time.sleep(0.003)

    if window == "hann":
      data = numpy.hanning(len(self.streamData)) * self.streamData
    else:
      data = self.streamData

    fft = numpy.fft.rfft(data)/self.frameSize
    self.fft = numpy.real(fft)**2 + numpy.imag(fft)**2
    self.fftFreqs = numpy.fft.rfftfreq(self.frameSize, 1.0/self.sampleRate)
    
    self.energyHistIndex = (self.energyHistIndex + 1) % self.energyHistSize
    self.energyHist[:, self.energyHistIndex] = self.fft
    
    streamData = self.streamData
    self.streamData = None
    return streamData
  
  
  def getFreqs(self, numBands=None, logScale=True):
    if numBands == None: numBands = len(self.fft)

    freqs = numpy.zeros(numBands, dtype=numpy.float)
    n = len(self.fft)

    if not logScale:
      bandWidth = int(numpy.ceil(float(n)/numBands))
      channels = numpy.arange(numBands*bandWidth).reshape((numBands, bandWidth))
      mask = channels>=n
      channels[mask] = 0
      
      freqs = self.fftFreqs.take(channels)
      freqs = numpy.ma.median(numpy.ma.masked_array(freqs, mask),axis=1)
    else:
      raise Exception()

    return freqs
      

  def _getEnergies(self, numBands=None, logScale=True):
    if numBands == None: numBands = len(self.fft)
    
    energies = numpy.zeros(numBands, dtype=numpy.float)
    n = len(self.fft)
    
    if not logScale:
      bandWidth = int(numpy.ceil(float(n)/numBands))
      channels = numpy.arange(numBands*bandWidth).reshape((numBands, bandWidth))
      mask = channels>=n
      channels[mask] = 0
      
      energies = self.fft.take(channels)
      energies = numpy.ma.masked_array(energies, mask).mean(axis=1)
    
    else:
      # logbandwidth = log2(1024)/20 = 10/20 = 1/2
      # 2^0.5 = 1.4, 2^1=2, 2^1.5=2.8, 2^2=4
      logBandWidth = numpy.log2(n) / numBands
      channelsPerBand = numpy.array([numpy.power(2,logBandWidth*i) for i in range(numBands)])
      channelsPerBand = channelsPerBand / channelsPerBand.sum() * n
      
      currChannel = 0
      for i in range(numBands):
        channelsThisBand = max(1, int(round(channelsPerBand[i])))
        endChannel = min(currChannel + channelsThisBand, n)
        channels = range(currChannel, endChannel)
        #print "log: bandwidth=%.2f; band=%d; %d fft channels = %s" % (logBandWidth, i, channelsThisBand, channels)
        nc = len(channels)
        energies[i] = self.fft.take(channels).sum() / nc
        
        #print self.fftFreqs.take(channels)
        #freqs[i] = numpy.median(self.fftFreqs.take(channels))
        freqs[i] = self.fftFreqs.take(channels)[(nc-1)/2:nc/2+1].mean() # middle one or two values
        
        currChannel = endChannel
  
    return energies


  def getEnergies(self, numBands=None, logScale=True, window=None, windowFunc=None):
    energies = self._getEnergies(numBands, logScale=logScale)

    if window is not None:
      assert(len(window)%2 == 1) # must be odd
      numNeighbors = len(window)/2

      energiesPad = numpy.concatenate(([1]*numNeighbors, energies, [1]*numNeighbors))
      for i in range(numBands):
        energies[i] = windowFunc(window * energiesPad[i:i+len(window)]) / windowFunc(window)
    
    return energies
    
    
  def calcPCA(self, components):
    if numpy.isfinite(self.energyHist).all():
      pca = PCA(n_components=components)
      x = numpy.transpose(self.energyHist) # now (time, bands)
      #x = scipy.stats.zscore(x, axis=1)
      X = pca.fit_transform(x)
      coefs = pca.explained_variance_ratio_[:components]
      return coefs, X[self.energyHistIndex,:]
    else:
      return None, None




