

from AuroraViz.CircularBuffer import CircularBuffer2D
import time
import numpy


def map(x, in_min, in_max, out_min, out_max):
  return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min

def constrain(val, low, hi):
  return min(max(low, val), hi)

def ema(prev, new, n):
  return prev + 1.0/n * (new - prev)



class FindBeatParams(object):
  def __init__(self, numBands, **kwargs):
    self.numBands = numBands
    self.histSize = 100
    self.beatHoldTime = 0.25
    self.beatWaitTime = 0.4
    self.avgWindow = 3
    self.derivDist = 2
    self.derivActions = []
    self.fftWindow = None
    self.logScale = True
    self.sensitivity = 3
    self.minOnsets = 1
    self.onsetCheck = None
    self.energyScale = 7

    self.__dict__.update(kwargs)


class FindBeats(object):
  def __init__(self, audioInput, params):
    self.audioInput = audioInput
    self.params = params

    self.energies = CircularBuffer2D(params.histSize, params.numBands)
    self.meanEnergies = CircularBuffer2D(params.histSize, params.numBands)
    self.derivEnergies = CircularBuffer2D(params.histSize, params.numBands)
    
    self.lastBeatTimes = numpy.zeros(params.numBands, numpy.float)
    self.onsets = numpy.zeros(params.numBands, numpy.bool)
    self.beats = numpy.zeros(params.numBands, numpy.bool)


    self.channelMap = self._getChannelMap()
    self.audioInput.start()

    fft, fftFreqs = self._calcFFT(fftWindow=self.params.fftWindow)
    self.freqs = self._getFreqs(fftFreqs)


  def stop(self):
    self.audioInput.stop()
  
  
  def findBeats(self):
    fft, fftFreqs = self._calcFFT(fftWindow=self.params.fftWindow)
    #freqs = self._getFreqs(fftFreqs)
    energies = self._getEnergies(fft)

    # transform energies to log scale
    energies = numpy.log10(energies) / self.params.energyScale
    energies[energies<0] = 0

    results = self._calcBeats(energies)

    for band in range(self.params.numBands):
      results[band]["freq"] = self.freqs[band]
    
    return results
  
  
  def _calcFFT(self, fftWindow=None):
    data = self.audioInput.get()

    if fftWindow == "hann":
      data = numpy.hanning(len(data)) * data
    
    fft = numpy.fft.rfft(data)/self.audioInput.frameSize
    fft = numpy.real(fft)**2 + numpy.imag(fft)**2
    fftFreqs = numpy.fft.rfftfreq(self.audioInput.frameSize, 1.0/self.audioInput.sampleRate)
  
    return fft, fftFreqs


  def _getFreqs(self, fftFreqs):
    channels, mask = self.channelMap
    freqs = fftFreqs.take(channels)
    return numpy.ma.median(numpy.ma.masked_array(freqs, mask),axis=1).data



#    if self.params.numBands == None: self.params.numBands = len(fft)
#    
#    freqs = numpy.zeros(self.params.numBands, dtype=numpy.float)
#    n = len(fft)
#    
#    if not self.params.logScale:
#      bandWidth = int(numpy.ceil(float(n)/self.params.numBands))
#      channels = numpy.arange(self.params.numBands*bandWidth).reshape((self.params.numBands, bandWidth))
#      mask = channels>=n
#      channels[mask] = 0
#      
#      freqs = fftFreqs.take(channels)
#      freqs = numpy.ma.median(numpy.ma.masked_array(freqs, mask),axis=1)
#    else:
##      raise Exception("LogScale not implemented")
#      logBandWidth = numpy.log2(n) / self.params.numBands
#      channelsPerBand = numpy.power(2,logBandWidth*numpy.arange(self.params.numBands))
#      channelsPerBand = channelsPerBand / channelsPerBand.sum() * n
#      channelsPerBand = channelsPerBand.astype(int)
#      channelsPerBand[channelsPerBand==0] = 1
#    
#    return freqs


  def _getChannelMap(self):
    n = self.audioInput.frameSize/2+1
  
    if not self.params.logScale:
      bandWidth = int(numpy.ceil(float(n)/self.params.numBands))
      channels = numpy.arange(self.params.numBands*bandWidth).reshape((self.params.numBands, bandWidth))
      mask = channels>=n
      channels[mask] = 0

      return channels, mask
    else:
      # logbandwidth = log2(1024)/20 = 10/20 = 1/2
      # 2^0.5 = 1.4, 2^1=2, 2^1.5=2.8, 2^2=4
      logBandWidth = numpy.log2(n) / self.params.numBands
      channelsPerBand = numpy.power(2,logBandWidth*numpy.arange(self.params.numBands))
      channelsPerBand = channelsPerBand / channelsPerBand.sum() * n
      channelsPerBand = channelsPerBand.astype(int)
      channelsPerBand[channelsPerBand==0] = 1
      
      channels = numpy.zeros((self.params.numBands, channelsPerBand.max()), numpy.int)
      mask = numpy.ones((self.params.numBands, channelsPerBand.max()), numpy.bool)
      currChannel = 0
      for band in range(self.params.numBands):
        channelsThisBand = max(1, int(round(channelsPerBand[band])))
        endChannel = min(currChannel + channelsThisBand, n)
        chs = range(currChannel, endChannel)
        channels[band][:len(chs)] = chs
        mask[band][:len(chs)] = False

      return channels, mask


  def _getEnergies(self, fft):
    if self.params.numBands == None: self.params.numBands = len(fft)
    
    #energies = numpy.zeros(self.params.numBands, dtype=numpy.float)
    #n = len(fft)
    
    channels, mask = self.channelMap
    energies = fft.take(channels)
    energies = numpy.ma.masked_array(energies, mask).mean(axis=1)
#    else:
#      #raise Exception("LogScale not implemented")
#    
#      # logbandwidth = log2(1024)/20 = 10/20 = 1/2
#      # 2^0.5 = 1.4, 2^1=2, 2^1.5=2.8, 2^2=4
#      logBandWidth = numpy.log2(n) / self.params.numBands
#      channelsPerBand = numpy.power(2,logBandWidth*numpy.arange(self.params.numBands))
#      channelsPerBand = channelsPerBand / channelsPerBand.sum() * n
#      channelsPerBand = channelsPerBand.astype(int)
#      channelsPerBand[channelsPerBand==0] = 1
#      
#      channels = numpy.zeros((self.params.numBands, channelsPerBand.max()), numpy.int)
#      mask = numpy.ones((self.params.numBands, channelsPerBand.max()), numpy.bool)
#      currChannel = 0
#      for band in range(self.params.numBands):
#        channelsThisBand = max(1, int(round(channelsPerBand[band])))
#        endChannel = min(currChannel + channelsThisBand, n)
#        chs = range(currChannel, endChannel)
#        channels[band][:len(chs)] = chs
#        mask[band][:len(chs)] = False
#
#        #print "log: bandwidth=%.2f; band=%d; %d fft channels = %s" % (logBandWidth, i, channelsThisBand, channels)
#
#      import pdb
#      pdb.set_trace()
#      energies = fft.take(channels.astype(int))
#      energies = numpy.ma.masked_array(energies, mask).mean(axis=1)


    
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

    return energies.data


  # Strategy: find the rate of change of the mean relative to a multiple of the rolling standard deviation
  # and allow requirement that multiple onsets occur at once
  # apply windowing to the spectral fluxes (will return 0 for edge bands)
  def _calcBeats(self, energies):
    # determine spectral fluxes of the moving avg of the energies
    self.energies.append(energies)
    emas = ema(self.meanEnergies.get(), energies, self.params.avgWindow)
    self.meanEnergies.append(emas)
    
    if "max" in self.params.derivActions:
      derivEs = numpy.array([self.meanEnergies.deriv(d) for d in range(1,self.params.derivDist+1)])
      #print derivEs.shape, (3, 64)
      derivEs = derivEs.max(axis=0)
    elif "sum" in self.params.derivActions:
      derivEs = numpy.array([self.meanEnergies.deriv(d) for d in range(1,self.params.derivDist+1)])
      #print derivEs.shape, (3, 64)
      derivEs = derivEs.sum(axis=0)
    else:
      derivEs = self.meanEnergies.deriv(self.params.derivDist)
    
    derivEs = numpy.clip(derivEs, 0, numpy.inf)
    self.derivEnergies.append(derivEs)
    derivEsAll = self.derivEnergies.get(80)
    
    if "increasing" in self.params.derivActions:
      mask = derivEsAll[1:,:] >= derivEsAll[:-1,:]
      tmp = numpy.zeros(derivEsAll.shape, numpy.float)
      tmp[1:,:] = mask * derivEsAll[1:,:]
      derivEsAll = tmp
    
    # find onsets
    stdDerivEs = numpy.std(derivEsAll[:-2,:], axis=0) #Esself.derivEnergies.std(80,-2)
    derivEs = derivEsAll[-1,:]
    
    derivCutoffEs = self.params.sensitivity * stdDerivEs
    self.onsets = derivEs > derivCutoffEs
    
    # then determine beats
    currentTime = time.time()
    holding = currentTime - self.lastBeatTimes <= self.params.beatHoldTime
    waiting = currentTime - self.lastBeatTimes <= self.params.beatWaitTime

    minOnsets = self.params.minOnsets
    numOnsets = self.onsets.sum()
    if self.params.onsetCheck == "neighbor" and self.params.minOnsets > 1:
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
    for band in range(self.params.numBands):
      result[band] = {"energy":energies[band], "meanE":emas[band],
        "derivE":derivEs[band], "derivCutoffE": derivCutoffEs[band],
        "onset":self.onsets[band], "beat":self.beats[band]}

    return result


  # get the intensity of the beat as it decays from the max value over the onset hold time
#  def getBeatRecentness(band):
#    currentTime = time.time()
#    return constrain(map(currentTime - self.lastBeatTimes[band], 0, self.beatHoldTime, 1.0, 0.0), 0.0, 1.0)

