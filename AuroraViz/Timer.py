import time

OUTPUT = True

class Timer:
  Timings = {}
  def __init__(self, name, iters=100):
    if name not in Timer.Timings:
      Timer.Timings[name] = [0,0]
    self.name = name
    self.iters = iters

  def __enter__(self):
    if OUTPUT:
      self.wall = time.time()
  
  def __exit__(self, *args):
    if OUTPUT:
      Timer.Timings[self.name][0] += 1
      Timer.Timings[self.name][1] += time.time() - self.wall

      if Timer.Timings[self.name][0] % self.iters == 0:
        print "%10s: %4.1fms" % (self.name, 1000*Timer.Timings[self.name][1]/Timer.Timings[self.name][0])
        Timer.Timings[self.name] = [0,0]


