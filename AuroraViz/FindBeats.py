

from AuroraViz.CircularBuffer import CircularBuffer2D
import time
import numpy


def map(x, in_min, in_max, out_min, out_max):
  return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min

def constrain(val, low, hi):
  return min(max(low, val), hi)

def ema(prev, new, n):
  return prev + 1.0/n * (new - prev)



class FindBeats(object):
  def __init__(self, audioInput, numBands, histSize=100, beatHoldTime=0.25, beatWaitTime=0.4,
               avgWindow=3, derivDist=2, derivFunc=numpy.max):
    self.audioInput = audioInput
    self.numBands = numBands
    self.beatHoldTime = beatHoldTime
    self.beatWaitTime = beatWaitTime
    self.avgWindow = avgWindow
    self.derivDist = derivDist
    self.derivFunc = derivFunc
    
    self.energies = CircularBuffer2D(histSize,numBands)
    self.meanEnergies = CircularBuffer2D(histSize,numBands)
    self.derivEnergies = CircularBuffer2D(histSize, numBands)
    
    self.lastBeatTimes = numpy.zeros(numBands, numpy.float)
    self.onsets = numpy.zeros(numBands, numpy.bool)
    self.beats = numpy.zeros(numBands, numpy.bool)

    self.audioInput.start()


  def stop(self):
    self.audioInput.stop()
  
  
  def findBeats(self, fftWindow=None, numBands=None, logScale=True,
                sensitivity=3, minOnsets=1, onsetCheck=None, energyScale=7):
    while not self.audioInput.hasNewData(): time.sleep(0.003)
    data = self.audioInput.getData()
    
    fft, fftFreqs = self._calcFFT(data, fftWindow=None)
    freqs = self._getFreqs(fft, fftFreqs, numBands=numBands, logScale=logScale)
    energies = self._getEnergies(fft, fftFreqs, numBands=numBands, logScale=logScale)

    # transform energies to log scale
    energies = numpy.log10(energies) / energyScale
    energies[energies<0] = 0

    results = self._calcBeats(energies, sensitivity=sensitivity, minOnsets=1, onsetCheck=onsetCheck)

    for band in range(numBands):
      results[band]["freq"] = freqs[band]
    
    return results
  
  
  def _calcFFT(self, data, fftWindow=None):
    if fftWindow == "hann":
      data = numpy.hanning(len(data)) * data
    
    fft = numpy.fft.rfft(data)/self.audioInput.frameSize
    fft = numpy.real(fft)**2 + numpy.imag(fft)**2
    fftFreqs = numpy.fft.rfftfreq(self.audioInput.frameSize, 1.0/self.audioInput.sampleRate)
  
    return fft, fftFreqs


  def _getFreqs(self, fft, fftFreqs, numBands=None, logScale=True):
    if numBands == None: numBands = len(fft)
    
    freqs = numpy.zeros(numBands, dtype=numpy.float)
    n = len(fft)
    
    if not logScale:
      bandWidth = int(numpy.ceil(float(n)/numBands))
      channels = numpy.arange(numBands*bandWidth).reshape((numBands, bandWidth))
      mask = channels>=n
      channels[mask] = 0
      
      freqs = fftFreqs.take(channels)
      freqs = numpy.ma.median(numpy.ma.masked_array(freqs, mask),axis=1)
    else:
      raise Exception("LogScale not implemented")
    
    return freqs


  def _getEnergies(self, fft, fftFreqs, numBands=None, logScale=True):
    if numBands == None: numBands = len(fft)
    
    energies = numpy.zeros(numBands, dtype=numpy.float)
    n = len(fft)
    
    if not logScale:
      bandWidth = int(numpy.ceil(float(n)/numBands))
      channels = numpy.arange(numBands*bandWidth).reshape((numBands, bandWidth))
      mask = channels>=n
      channels[mask] = 0
      
      energies = fft.take(channels)
      energies = numpy.ma.masked_array(energies, mask).mean(axis=1)
    
    else:
      raise Exception("LogScale not implemented")
    
      # logbandwidth = log2(1024)/20 = 10/20 = 1/2
      # 2^0.5 = 1.4, 2^1=2, 2^1.5=2.8, 2^2=4
#      logBandWidth = numpy.log2(n) / numBands
#      channelsPerBand = numpy.array([numpy.power(2,logBandWidth*i) for i in range(numBands)])
#      channelsPerBand = channelsPerBand / channelsPerBand.sum() * n
#      
#      currChannel = 0
#      for i in range(numBands):
#        channelsThisBand = max(1, int(round(channelsPerBand[i])))
#        endChannel = min(currChannel + channelsThisBand, n)
#        channels = range(currChannel, endChannel)
#        #print "log: bandwidth=%.2f; band=%d; %d fft channels = %s" % (logBandWidth, i, channelsThisBand, channels)
#        nc = len(channels)
#        energies[i] = self.fft.take(channels).sum() / nc
#        
#        #print self.fftFreqs.take(channels)
#        #freqs[i] = numpy.median(self.fftFreqs.take(channels))
#        freqs[i] = self.fftFreqs.take(channels)[(nc-1)/2:nc/2+1].mean() # middle one or two values
#        
#        currChannel = endChannel

    return energies


  # Strategy: find the rate of change of the mean relative to a multiple of the rolling standard deviation
  # and allow requirement that multiple onsets occur at once
  # apply windowing to the spectral fluxes (will return 0 for edge bands)
  def _calcBeats(self, energies, sensitivity, minOnsets=1, onsetCheck=None):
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
    derivCutoffEs = sensitivity * stdDerivEs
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


    result = {}
    for band in range(self.numBands):
      result[band] = {"energy":energies[band], "meanE":emas[band],
        "derivE":derivEs[band], "derivCutoffE": derivCutoffEs[band],
        "onset":self.onsets[band], "beat":self.beats[band]}

    return result


  # get the intensity of the beat as it decays from the max value over the onset hold time
#  def getBeatRecentness(band):
#    currentTime = time.time()
#    return constrain(map(currentTime - self.lastBeatTimes[band], 0, self.beatHoldTime, 1.0, 0.0), 0.0, 1.0)

