import time

class Timer:
  Timings = {}
  def __init__(self, name, iters=100, output=True):
    if name not in Timer.Timings:
      Timer.Timings[name] = [0,0]
    self.name = name
    self.iters = iters
    self.output = output

  def __enter__(self):
    if self.output:
      self.wall = time.time()
  
  def __exit__(self, *args):
    if self.output:
      Timer.Timings[self.name][0] += 1
      Timer.Timings[self.name][1] += time.time() - self.wall

      if Timer.Timings[self.name][0] % self.iters == 0:
        print "%10s: %4.1fms" % (self.name, 1000*Timer.Timings[self.name][1]/Timer.Timings[self.name][0])
        Timer.Timings[self.name] = [0,0]


