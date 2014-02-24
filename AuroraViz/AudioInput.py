import pyaudio
import numpy
import scipy
import time
import pandas


class AudioInput(object):
  def __init__(self, frameSize=1024, sampleRate=44100):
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
      #if flags & pyaudio.paInputOverflow:   print "Input Overflow"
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
  
  
  def getData(self):
    return self.streamData
  
  
  def clearData(self):
    """ Reset data so hasNewData() returns False until new data is available """
    self.streamData = None


