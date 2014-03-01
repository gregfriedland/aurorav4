import pyaudio
import numpy
import time
from threading import Lock


class AudioInput(object):
  def __init__(self, frameSize=1024, sampleRate=44100):
    # the sound card on the BBB works best in 512 byte chunks
    self.frameSize = 512
    assert(frameSize%self.frameSize == 0)
    self.multiple = frameSize / self.frameSize
    
    self.stream = None
    self.streamData = []
    self.sampleRate = sampleRate
    self.lastGetTime = time.time()
    self.lock = Lock()
  
  
  def start(self):
    p = pyaudio.PyAudio()
    defaultDevice = p.get_default_input_device_info()
    print "Default input device:", defaultDevice
    print "Is desired audio format supported: ", p.is_format_supported(self.sampleRate, input_device=defaultDevice['index'],
                                                          input_channels=1, input_format=pyaudio.paInt16, output_device=None, output_channels=None, output_format=None)
                                
    self.stream = p.open(format=pyaudio.paInt16,channels=1,rate=self.sampleRate,input=True,frames_per_buffer=self.frameSize,
                         stream_callback=lambda id,fc,ti,f: self.callback(id,fc,ti,f))
  
  
  def callback(self, in_data, frame_count, time_info, flags):
    if flags != 0:
      if flags & pyaudio.paInputOverflow:   print "Input Overflow"
      if flags & pyaudio.paInputUnderflow:  print "Input Underflow"
      if flags & pyaudio.paOutputOverflow:  print "Output Overflow"
      if flags & pyaudio.paOutputUnderflow: print "Output Underflow"
      if flags & pyaudio.paPrimingOutput:   print "Priming Output"
    
    with self.lock:
      self.streamData.append(numpy.fromstring(in_data,dtype=numpy.int16))

    return (None, pyaudio.paContinue)
  
  
  def stop(self):
    self.stream.close()

  #@profile
  def get(self):
    """ Blocks until data is received from the audio input """
    while True:
      n = len(self.streamData)
      if n >= self.multiple:
        #print n, self.multiple
        break
      time.sleep(0.003)


    with self.lock:
      data = self.streamData
      self.streamData = []
    #print "##### Data (%d chunks: %d): %.3f" % (n, data.shape[0], time.time() - self.lastGetTime)

    self.lastGetTime = time.time()
    return numpy.concatenate(data)
  


