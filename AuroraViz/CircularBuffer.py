import numpy
import pandas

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
  

  def getCapacity(self):
    return self.capacity


  def getData(self):
    return self.buf


  # index increments before adding an entry so index points to current entry
  def append(self, val):
    self.index = (self.index+1) % self.capacity
    self.buf[self.index] = val


  def get(self, index=None, offset=None):
    if index is not None:
      index %= self.capacity
    elif offset is not None:
      index = (self.index + offset) % self.capacity
    else:
      index = self.index

    return self.buf[index]


  def __str__(self):
    return "CircularBuffer: index=%d\n%s" % (self.index, str(self.buf))


  def median(self, n=None):
    """ Median of last N elements before current index """
    if n is None:
      tmp = self.buf
    else:
      tmp = numpy.take(self.buf, range(self.index-n+1, self.index+1), mode="wrap")
    
    return numpy.median(tmp)

  def std(self, n=None):
    """ Standard deviation of last N elements before current index """
    if n is None:
      tmp = self.buf
    else:
      tmp = numpy.take(self.buf, range(self.index-n+1, self.index+1), mode="wrap")
    
    return numpy.std(tmp)


  def mad(self, n=None):
    """ MAD of last N elements before current index """
    if n is None:
      tmp = self.buf
    else:
      tmp = numpy.take(self.buf, range(self.index-n+1, self.index+1), mode="wrap")

    return numpy.median(numpy.abs(tmp - numpy.median(tmp)))


  def deriv(self, n):
    return self.buf[self.index] - self.buf[(self.index-n)%self.capacity]


  def mean(self, n=None):
    """ Mean of last N elements before current index """
    if n is None:
      return self.buf.mean()
    else:
      return numpy.take(self.buf, range(self.index-n+1, self.index+1), mode="wrap").mean()


  def ema(self, n):
    tmp = numpy.take(self.buf, range(self.index-n+1, self.index+1), mode="wrap")
    return pandas.stats.moments.ewma(tmp, span=n)[-1]


  def emstd(self, n):
    tmp = numpy.take(self.buf, range(self.index-n+1, self.index+1), mode="wrap")
    return pandas.stats.moments.ewmstd(tmp, span=n)[-1]


  def ma(self, n):
    tmp = numpy.take(self.buf, range(self.index-n+1, self.index+1), mode="wrap")
    return pandas.stats.moments.rolling_mean(tmp, n)[-1]


  def mstd(self, n):
    tmp = numpy.take(self.buf, range(self.index-n+1, self.index+1), mode="wrap")
    return pandas.stats.moments.rolling_std(tmp, n)[-1]


