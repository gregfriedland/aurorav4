import numpy

class CircularBuffer(object):
  def __init__(self, capacity):
    self.capacity = capacity
    self.buf = numpy.zeros(capacity, numpy.float)
    self.index = 0

  def clear(self):
    self.buf = numpy.zeros(capacity, numpy.float)
    self.index = 0
  
  def getIndex(self):
    return self.index
  
  def getOffsetIndex(self, offset):
    i = (self.index + offset) % self.capacity

  def getCapacity(self):
    return self.capacity

  def getData(self):
    return self.buf

  # index increments before adding an entry so index points to current entry
  def append(self, val):
    self.index = (self.index+1) % self.capacity
    self.buf[self.index] = val

  def set(self, val, index=None):
    if index is None:
      index = self.index
    else:
      index %= self.capacity
    self.buf[index] = val
    
  def get(self, index=None):
    if index is None:
      index = self.index
    else:
      index %= self.capacity
    return self.buf[index]

  def getPrev(self):
    return self.get(-1)

  def __str__(self):
    return "CircularBuffer: index=%d\n%s" % (self.index, str(self.buf))

  def median(self):
    return numpy.median(self.buf)

  def mad(self):
    return numpy.median(numpy.abs(self.buf - numpy.median(self.buf)))

  # not inclusive
  def mean(self, start=0, end=None):
    if end is None:
      end = self.capacity
    elif end < start:
      end += self.capacity
#    else:
#      end += 1

    indices = [i%self.capacity for i in range(start, end)]
    return self.buf[indices].mean()
