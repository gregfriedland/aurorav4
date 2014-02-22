from AuroraViz.AudioAnalyzer import AudioAnalyzer
import numpy
import matplotlib
matplotlib.use("TkAgg")
import pylab
import time




if __name__ == "__main__":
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
