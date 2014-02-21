class EMA(object):
  def __init__(self, N):
    self.ma = None
    self.maLast = None
    self.N = N
  
  
  def add(self, val):
    self.maLast = self.ma
    if self.ma is None:
      self.ma = val
    else:
      self.ma = self.ma + 1.0/self.N * (val - self.ma)

    return self.ma
    
  
  def get(self):
    return self.ma


  def getLast(self):
    return self.maLast


