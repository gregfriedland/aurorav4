import pyaudio
import numpy


def chunks(l, n):
  """ Yield successive n-sized chunks from l.
    """
  for i in xrange(0, len(l), n):
    yield l[i:i+n]


class AudioAnalyzer(object):
  def __init__(self, frameSize=2048, sampleRate=44100):
    self.stream = None
    self.streamData = None
    self.frameSize = frameSize
    self.sampleRate = sampleRate
  
  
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
  

  def calcFFT(self):
#    try:
#      in_data = self.stream.read(self.frameSize)
#      self.streamData = numpy.fromstring(in_data,dtype=numpy.int16)
#    except IOError, e:
#      print e
#      #self.fftFreqs, self.fft = None, None
#      return
#

    while not self.hasNewData(): time.sleep(0.001)

    self.fftFreqs = numpy.fft.rfftfreq(self.frameSize, 1.0/self.sampleRate)
    fft = numpy.fft.rfft(self.streamData)/self.frameSize
    self.fft = numpy.real(fft)**2 + numpy.imag(fft)**2
  
    streamData = self.streamData
    self.streamData = None
    return streamData


  def getEnergies(self, numBands=20, logScale=True):
    freqs = numpy.zeros(numBands, dtype=numpy.float)
    energies = numpy.zeros(numBands, dtype=numpy.float)
    n = len(self.fft)

    if not logScale:
      bandWidth = int(numpy.ceil(float(n)/numBands))
      for i, channels in enumerate(chunks(range(n), bandWidth)):
        energies[i] = self.fft.take(channels).sum() / len(channels)
        freqs[i] = numpy.median(self.fftFreqs.take(channels))
    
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
        energies[i] = self.fft.take(channels).sum() / len(channels)

        freqs[i] = numpy.median(self.fftFreqs.take(channels))

        currChannel = endChannel

    return freqs, energies



if __name__ == "__main__":
  import matplotlib
  matplotlib.use("TkAgg")
  import pylab
  import time
  
  lastPlotTime = time.time()
  plot = False, False, True
  logYScale = False
  numBands = 10
  aa = AudioAnalyzer()
  aa.start()

  xs = numpy.arange(numBands)
  rawData = aa.calcFFT()
  freqsLin, eLin = aa.getEnergies(numBands=numBands, logScale=False)
  freqsLog, eLog = aa.getEnergies(numBands=numBands, logScale=True)

  if plot:
    pylab.ion()
    fig = pylab.figure()
    ax1 = fig.add_subplot(311)
    ax2 = fig.add_subplot(312)
    ax3 = fig.add_subplot(313)

    if plot[0]: line1 = ax1.plot(numpy.arange(len(rawData)), rawData, 'r-')[0]
    if logYScale:
      if plot[1]: line2 = ax2.semilogy(xs,eLin, 'b-')[0]
      if plot[2]: line3 = ax3.semilogy(xs,eLog, 'b-')[0]
    else:
      if plot[1]: line2 = ax2.plot(xs,eLin, 'b-')[0]
      if plot[2]: line3 = ax3.plot(xs,eLog, 'b-')[0]

    ax2.set_xticklabels(["%.0f"%f for f in freqsLin], rotation=90)
    ax3.set_xticklabels(["%.0f"%f for f in freqsLog], rotation=90)
    fig.canvas.draw()

  while True:
    rawData = aa.calcFFT()
    freqsLin, eLin = aa.getEnergies(numBands=numBands, logScale=False)
    freqsLog, eLog = aa.getEnergies(numBands=numBands, logScale=True)
    #print " ".join(["%8.1e"%e for e in energies])

    if plot:
      if time.time() < lastPlotTime + 0.2:
        continue
      else:
        lastPlotTime = time.time()
      
      if plot[0]:
        line1.set_ydata(rawData)
        ymin1, ymax1 = ax1.get_ylim()
        ax1.set_ylim(min(ymin1, rawData.min()),max(ymax1, rawData.max()))
      
      if plot[1]:
        line2.set_ydata(eLin)
        ymin2, ymax2 = ax2.get_ylim()
        #ax2.set_ylim(1, max(eLin.max(), ymax2))
        ax2.set_ylim(1, max(eLin.max(), 1000))

      if plot[2]:
        line3.set_ydata(eLog)
        ymin3, ymax3 = ax3.get_ylim()
        #ax3.set_ylim(1, max(eLog.max(), ymax3))
        ax3.set_ylim(1, max(eLog.max(), 1000))

      #fig.tight_layout()
      fig.canvas.draw()
    #time.sleep(0.02)
