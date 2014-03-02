import pyaudio
import numpy
import time, sys
from threading import Lock


#!/usr/bin/env python

#import alsaaudio as aa
#import audioop
#from time import sleep
#
#import RPi.GPIO as GPIO
#GPIO.setmode(GPIO.BOARD)
#GPIO.setwarnings(False)
#
##Define physical header pin numbers for 6 LEDs
#RPiPins=[11,12,13,15,16,18]
##Set all pins as output
#for pin in RPiPins:
#  GPIO.setup(pin, GPIO.OUT)
#
## Set up audio
#data_in = aa.PCM(aa.PCM_CAPTURE, aa.PCM_NONBLOCK)
#data_in.setchannels(2)
#data_in.setrate(44100)
#data_in.setformat(aa.PCM_FORMAT_S16_LE)
#
#data_in.setperiodsize(256)
#
#while True:
#  # Read data from device
#  l,data = data_in.read()
#  if l:
#    # catch frame error
#    try:
#      max_vol=audioop.max(data,2)
#      scaled_vol = max_vol//4680
#      if scaled_vol==0:
#        for pin in range(0,6):
#          GPIO.output(RPiPins[pin], False)
#      else:
#        for pin in range(0,scaled_vol):
#          GPIO.output(RPiPins[pin], True)
#        for pin in range(scaled_vol,6):
#          GPIO.output(RPiPins[pin], False)
#    
#    except audioop.error, e:
#      if e.message !="not a whole number of frames":
#        raise e
#

#

class AudioInput(object):
  def __init__(self, frameSize=1024, sampleRate=44100, bundleSize=1):
    # the sound card on the BBB works best in 512 byte chunks
    self.frameSize = frameSize
    self.bundleSize = bundleSize
    self.sampleRate = sampleRate
    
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
      if n >= self.bundleSize:
        break
      time.sleep(0.003)


    with self.lock:
      data = self.streamData
      self.streamData = []
    
    data = numpy.concatenate(data)
    print "##### Data (%d bundles: %d): %.3f" % (n, data.shape[0], time.time() - self.lastGetTime)

    self.lastGetTime = time.time()
    return data
  


if sys.platform == "linux2":
  import alsaaudio

  class AudioInputAlsa(object):
    def __init__(self, frameSize=1024, sampleRate=44100, bundleSize=1):
      print "Cards found:", alsaaudio.cards()
    
      self.inp = alsaaudio.PCM(alsaaudio.PCM_CAPTURE, alsaaudio.PCM_NORMAL, card=alsaaudio.cards()[-1])
      self.inp.setchannels(1)
      self.inp.setrate(sampleRate)
      self.inp.setformat(alsaaudio.PCM_FORMAT_S16_LE)
      self.inp.setperiodsize(frameSize)

      self.sampleRate = sampleRate
      self.frameSize = frameSize
      self.bundleSize = bundleSize

      self.lastGetTime = time.time()

    def get(self):
      """ Blocks until data is received from the audio input """
      datas = []
      while True:
        nframes, data = self.inp.read()
        #print "Expected %d at %d: %d, %d" % (self.frameSize, self.sampleRate, nframes, len(data))
        sys.stdout.flush()

        if nframes > 0:
          data = numpy.fromstring(data,dtype=numpy.int16)
          datas.append(data)
          
          if len(datas) >= self.bundleSize:
            break
        time.sleep(0.1)

      data = numpy.concatenate(datas)
      print "##### Data (%d bundles: %d): %.3f" % (len(datas), data.shape[0], time.time() - self.lastGetTime)
      self.lastGetTime = time.time()
    
      return data


    def start(self):
      pass


    def stop(self):
      pass
