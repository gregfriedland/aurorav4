import sys, time
import pygame
import AudioAnalyzer

if __name__ == "__main__":
  pygame.init()
  window = pygame.display.set_mode((640, 480))
  clock = pygame.time.Clock()
  
  aa = AudioAnalyzer.AudioAnalyzer()
  
  x = 50
  y = 50
  while True:
    clock.tick(50)
    window.fill((0,0,0))
    pygame.draw.circle(window, (255,0,0), (x,y), 20)
    pygame.display.flip()

    x += 11
    #time.sleep(0.01)