

from AuroraViz.CircularBuffer import CircularBuffer2D
import time
import numpy


def map(x, in_min, in_max, out_min, out_max):
  return (x - in_min) * (out_max - out_min) / (in_max - in_min) + out_min


def constrain(val, low, hi):
  return min(max(low, val), hi)


def ma(prev, new, n):
  return prev + 1.0/n * (new - prev) # prev + new/n - prev/n = prev*((n-1)/n) + new/n = (prev*(n-1) + new)/n


def ema(prev, new, a):
  return a*prev + (1 - a) * new


class MovingStd(object):
  def __init__(self, shape, a):
    self.a = a
    self.var = numpy.zeros(shape, numpy.float)
    self.ema = numpy.zeros(shape, numpy.float)

  def update(self, vals):
    #emaNew = ema(self.ema, vals, self.a)
    diff = vals - self.ema
    incr = (1 - self.a) * diff
    self.ema += incr
    
    self.var = self.a * (self.var + diff * incr)
  
  def get(self):
    return numpy.sqrt(self.var)



def chunks(l, n):
  """ Yield successive n-sized chunks from l. """
  for i in xrange(0, len(l), n):
    yield l[i:i+n]




class FindBeatParams(object):
  def __init__(self, numCalcBands, numGroupBands, **kwargs):
    self.numCalcBands = numCalcBands
    self.numGroupBands = numGroupBands
    self.minOnsetsGroup = 1    # how many onests needed within groups
    self.minOnsetsOut = 1      # how many onsets needed after grouping
    self.minOnsetsPreGroup = 1 # how many total onsets needed before grouping (applied first)
    #self.histSize = 100
    self.beatHoldTime = 0.25
    self.beatWaitTime = 0.4
    self.avgWindow = 3
    self.stdAlpha = 0.01 # weight of contribution of new values to exponentionally weighted moving std (lower means slower decay of previous value)
    self.derivDist = 2
    self.derivActions = []
    self.fftWindow = None
    self.logScale = True
    self.sensitivity = 3
    self.onsetCheck = None
    self.energyScale = 7
    self.onsetWait = 0 # how many cycles to wait before the next onset is allowed

    self.__dict__.update(kwargs)


class FindBeats(object):
  def __init__(self, audioInput, params):
    self.audioInput = audioInput
    self.params = params
    #self.histSize = max(self.params.derivDist, self.params.onsetWait)

    #self.energies = CircularBuffer2D(params.histSize, params.numCalcBands)
    self.meanEnergies = CircularBuffer2D(self.params.derivDist, params.numCalcBands)
    #self.derivEnergies = CircularBuffer2D(params.histSize, params.numCalcBands)
    #self.derivCuttofEs = CircularBuffer2D(params.histSize, params.numCalcBands)
    self.onsets = CircularBuffer2D(self.params.onsetWait, params.numCalcBands)
    self.derivEMStd = MovingStd((params.numCalcBands), 1-params.stdAlpha)
    
    self.lastBeatTimesCalc = numpy.zeros(params.numCalcBands, numpy.float)
    self.lastBeatTimesGroup = numpy.zeros(params.numGroupBands, numpy.float)


    self.channelMap = self._getChannelMap()
    self.audioInput.start()

    #fft = self._calcFFT(fftWindow=self.params.fftWindow)
    self.freqs = self._getFreqs()


  def stop(self):
    self.audioInput.stop()
  
  
  def findBeats(self):
    fft = self._calcFFT(fftWindow=self.params.fftWindow)
    #freqs = self._getFreqs(fftFreqs)
    energies = self._getEnergies(fft)

    # transform energies to log scale
    energies = numpy.log10(energies) / self.params.energyScale
    energies[energies<0] = 0

    results = self._findOnsets(energies)
    results["freq"] = self.freqs
    
    reducedResults = self._groupResults(results)
    
    reducedResults["beat"] = self._findBeats(reducedResults["onset"], self.lastBeatTimesGroup)
    if self.params.numCalcBands != self.params.numGroupBands:
      # beats should showing grouping
      #results["beat"] = [numpy.repeat(reducedResults["beat"][band],self.params.numCalcBands/self.params.numGroupBands) for band in range(self.params.numGroupBands)]
      #results["beat"] = numpy.concatenate(results["beat"])
      results["beat"] = numpy.repeat(reducedResults["beat"], self.params.numCalcBands/self.params.numGroupBands)
    else:
      results["beat"] = self._findBeats(results["onset"], self.lastBeatTimesCalc)
    
    return reducedResults, results
  
  
#  def _getFreqs(self):
#    fftFreqs = numpy.fft.rfftfreq(self.audioInput.frameSize, 1.0/self.audioInput.sampleRate)

  def _calcFFT(self, fftWindow=None):
    data = self.audioInput.get()

    if fftWindow == "hann":
      data = numpy.hanning(len(data)) * data
    
    fft = numpy.fft.rfft(data)/self.audioInput.frameSize
    #fft = numpy.real(fft)**2 + numpy.imag(fft)**2
    fft = numpy.square(numpy.absolute(fft))
    #fftFreqs = numpy.fft.rfftfreq(self.audioInput.frameSize, 1.0/self.audioInput.sampleRate)
  
    return fft


  def _getFreqs(self):
    channels, mask = self.channelMap
    fftFreqs = numpy.fft.rfftfreq(self.audioInput.frameSize, 1.0/self.audioInput.sampleRate)
    freqs = fftFreqs.take(channels)
    return numpy.ma.median(numpy.ma.masked_array(freqs, mask),axis=1).data


  def _getChannelMap(self):
    n = self.audioInput.frameSize/2+1
  
    if not self.params.logScale:
      bandWidth = int(numpy.ceil(float(n)/self.params.numCalcBands))
      channels = numpy.arange(self.params.numCalcBands*bandWidth).reshape((self.params.numCalcBands, bandWidth))
      mask = channels>=n
      channels[mask] = 0

      return channels, mask
    else:
      # logbandwidth = log2(1024)/20 = 10/20 = 1/2
      # 2^0.5 = 1.4, 2^1=2, 2^1.5=2.8, 2^2=4
      logBandWidth = numpy.log2(n) / self.params.numCalcBands
      channelsPerBand = numpy.power(2,logBandWidth*numpy.arange(self.params.numCalcBands))
      channelsPerBand = channelsPerBand / channelsPerBand.sum() * n
      channelsPerBand = channelsPerBand.astype(int)
      channelsPerBand[channelsPerBand==0] = 1
      
      channels = numpy.zeros((self.params.numCalcBands, channelsPerBand.max()), numpy.int)
      mask = numpy.ones((self.params.numCalcBands, channelsPerBand.max()), numpy.bool)
      currChannel = 0
      for band in range(self.params.numCalcBands):
        channelsThisBand = max(1, int(round(channelsPerBand[band])))
        endChannel = min(currChannel + channelsThisBand, n)
        chs = range(currChannel, endChannel)
        currChannel = endChannel
        channels[band,:len(chs)] = chs
        mask[band,:len(chs)] = False

      return channels, mask


  def _getEnergies(self, fft):
    if self.params.numCalcBands == None: self.params.numCalcBands = len(fft)
    
    channels, mask = self.channelMap
    energies = fft.take(channels)
#    energies2 = numpy.ma.masked_array(energies, mask).mean(axis=1)
#    print energies2

#    maskNan = numpy.ones(mask.shape, numpy.float)
#    maskNan[mask] = numpy.nan
#    energies2 = numpy.nanmean(energies*maskNan, axis=1)
#    print maskNan
#    print energies2
#    print


    # speed up
    mask2 = 1-mask.astype(numpy.float)
    energiesSum = (mask2*energies).sum(axis=1)
    energiesCount = mask2.sum(axis=1)
    energies3 = energiesSum/energiesCount
    
#    print energies[:2,:10]
#    print ~mask[:2,:10]
#    print energies[~mask][:20]
#    print
#    print mask
#    print energies3
#    print

    return energies3


  # Strategy: find the rate of change of the mean relative to a multiple of the rolling standard deviation
  # and allow requirement that multiple onsets occur at once
  # apply windowing to the spectral fluxes (will return 0 for edge bands)
  def _findOnsets(self, energies):
    # determine spectral fluxes of the moving avg of the energies
    mas = ma(self.meanEnergies.get(), energies, self.params.avgWindow)
    
    if "max" in self.params.derivActions:
      derivEs = mas - self.meanEnergies.getData()
      #derivEs = numpy.array([self.meanEnergies.deriv(d) for d in range(1,self.params.derivDist+1)])
      #print derivEs.shape, (3, 64)
      derivEs = derivEs.max(axis=0)
    elif "sum" in self.params.derivActions:
      derivEs = mas - self.meanEnergies.getData()
#      derivEs = numpy.array([self.meanEnergies.deriv(d) for d in range(1,self.params.derivDist+1)])
      #print derivEs.shape, (3, 64)
      derivEs = derivEs.sum(axis=0)
    else:
      derivEs = self.meanEnergies.deriv(self.params.derivDist)

    self.meanEnergies.append(mas)

    # first find the derivEs (the flux) and its recent variance
    derivEs = numpy.clip(derivEs, 0, numpy.inf)

    # if an onset has occurred recently, don't record this derivE
    if self.params.onsetWait > 0:
      pastOnsets = self.onsets.getData()
      hasRecentOnsets = pastOnsets.sum(axis=0) >= 1
      derivEs *= 1-hasRecentOnsets

#    stdDerivEs1 = self.derivEnergies.std(n=80) # FIX
    #self.derivEnergies.append(derivEs)
    
    # set fluxes to zero if they are not increasing
#    if "increasing" in self.params.derivActions:
#      mask = derivEsAll[1:,:] > derivEsAll[:-1,:]
#      tmp = numpy.zeros(derivEsAll.shape, numpy.float)
#      tmp[1:,:] = mask * derivEsAll[1:,:]
#      derivEsAll = tmp

    # get the moving standard deviation, then update it with the new values
    stdDerivEs = self.derivEMStd.get()
#    print stdDerivEs1[:10]
#    print stdDerivEs[:10]
#    print numpy.abs(stdDerivEs1 - stdDerivEs).max()
#    print
    self.derivEMStd.update(derivEs)

    derivCutoffEs = self.params.sensitivity * stdDerivEs
    onsets = derivEs > derivCutoffEs
    
    self.onsets.append(onsets)

    return {"energy":energies, "meanE":self.meanEnergies.get(), "derivE":derivEs,
      "derivCutoffE":derivCutoffEs, "onset":onsets }


  def _findBeats(self, onsets, lastBeatTimes):
    # then determine beats
    currentTime = time.time()
    holding = currentTime - lastBeatTimes <= self.params.beatHoldTime
    waiting = currentTime - lastBeatTimes <= self.params.beatWaitTime

    minOnsets = self.params.minOnsetsOut
    numOnsets = onsets.sum()
    if self.params.onsetCheck == "neighbor" and self.params.minOnsets > 1:
      # 3: ooo111011ooo & oo110110oooo & oooo011101o = ooo010000ooo
      # 2: oo111011oo & o110110ooo = oo110010oo
      before, after = minOnsets/2, minOnsets-minOnsets/2-1
      onsetsPad = numpy.pad(onsets, (minOnsets, minOnsets), 'constant', constant_values=(0,0))
      
      enoughOnsets = numpy.roll(onsetsPad, -before)
      for i in range(-before+1, after+1):
        enoughOnsets = enoughOnsets & numpy.roll(onsetsPad, i)
      enoughOnsets = enoughOnsets[minOnsets:-minOnsets]
    else:
      enoughOnsets = onsets & (numOnsets >= minOnsets)
  
    beats = numpy.zeros(onsets.shape, numpy.bool)
    beats[holding] = True
#    beats[~holding & waiting] = False
#    beats[~holding & ~waiting & enoughOnsets] = True
#    lastBeatTimes[~holding & ~waiting & enoughOnsets] = currentTime
    waitingNotHolding = ~holding & waiting
    beats[waitingNotHolding] = False
    enoughOnsetsNotWaitingNotHolding = ~holding & ~waiting & enoughOnsets
    beats[enoughOnsetsNotWaitingNotHolding] = True
    lastBeatTimes[enoughOnsetsNotWaitingNotHolding] = currentTime

    return beats
#    print "onsets ", self.onsets.astype(int)[:15]
#    print "holding", holding.astype(int)[:15]
#    print "waiting", waiting.astype(int)[:15]
#    print "eOnsets", enoughOnsets.astype(int)[:15]
#    print "beats  ", self.beats.astype(int)[:15]
#    print "time   ", (self.lastBeatTimes[:15]*1000).astype(int)%1000
#    print


  def _groupResults(self, results):
    ncb, ngb = self.params.numCalcBands, self.params.numGroupBands
    
    if ncb == ngb:
      #results["groupOnset"] = results["onset"]
      return results
    assert(ngb < ncb and ncb % ngb == 0)

    # split the calculated bands evenly into groups
    #bandGroups = chunks(range(ncb), int(numpy.ceil(float(ncb)/ngb)))
    bandsPerGroup = ncb / ngb
    bandGroups = numpy.arange(ncb).reshape((ngb, bandsPerGroup))
    mids = bandGroups[:,bandsPerGroup/2]

    # look for numOnsets > minOnsetsGroup to determine if there's an onset for this outBand
    
    onsetsCalc = results["onset"]
    if onsetsCalc.sum(axis=0) >= self.params.minOnsetsPreGroup:
      numGroupOnsets = numpy.take(onsetsCalc, bandGroups).sum(axis=1)
      groupOnsets = numGroupOnsets >= self.params.minOnsetsGroup
    else:
      groupOnsets = numpy.zeros(ngb, numpy.bool)
    
    # speed up
#    for band, group in enumerate(bandGroups):
#      if onsetsCalc.sum(axis=0) >= self.params.minOnsetsPreGroup:
#        numGroupOnsets = numpy.take(onsetsCalc, group).sum()
#        groupOnsets[band] = numGroupOnsets >= self.params.minOnsetsGroup
      #mids[band] = group[len(group)/2]
    
#    mids = numpy.zeros(ngb, numpy.int)
    reducedResults = {}
    for key, vals in results.iteritems():
      reducedResults[key] = results[key].take(mids)
    reducedResults["onset"] = groupOnsets
    
    return reducedResults
    


