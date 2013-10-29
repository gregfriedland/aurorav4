/*
  Required Connections
  --------------------
    pin 2:  LED Strip #1    OctoWS2811 drives 8 LED Strips.
    pin 14: LED strip #2    All 8 are the same length.
    pin 7:  LED strip #3
    pin 8:  LED strip #4    A 100 ohm resistor should used
    pin 6:  LED strip #5    between each Teensy pin and the
    pin 20: LED strip #6    wire to the LED strip, to minimize
    pin 21: LED strip #7    high frequency ringining & noise.
    pin 5:  LED strip #8
    pin 15 & 16 - Connect together, but do not use
    pin 4 - Do not use
    pin 3 - Do not use as PWM.  Normal use is ok.
    pin 1 - Output indicating CPU usage, monitor with an oscilloscope,
            logic analyzer or even an LED (brighter = CPU busier)
*/

#define LED_TYPE 2801
#define WIDTH 32
#define HEIGHT 17

#if (LED_TYPE==2811)
  #include <OctoWS2811.h>
  #define LEDS_PER_STRIP (WIDTH*HEIGHT/8)

  DMAMEM int displayMemory[LEDS_PER_STRIP*6];
  int drawingMemory[LEDS_PER_STRIP*6];
  OctoWS2811 leds(LEDS_PER_STRIP, displayMemory, drawingMemory, WS2811_GRB | WS2811_800kHz);
#else
  #include "FastSPI_LED2.h"
  #define CLOCK_PIN 2 // data line 1
  #define DATA_PIN 14 // data line 2
  CRGB leds[WIDTH*HEIGHT];
  uint8_t pixelBuffer[WIDTH*HEIGHT*3];
#endif


void setup() {
	// sanity check delay - allows reprogramming if accidently blowing power w/leds
  delay(2000);

  Serial.begin(38400);
  Serial.println("Setup started");
  Serial.setTimeout(50);

#if (LED_TYPE==2811)
  leds.begin();
#else
  FastLED.addLeds<WS2801, DATA_PIN, CLOCK_PIN, RGB>(leds, WIDTH*HEIGHT);
#endif
  Serial.println("Setup done");
}

static int i=0;
void loop() {
#if (LED_TYPE==2811)
  // FIX: this won't work yet because the data order expected is probably different than the one being sent: check VideoDisplay pde sketch
  int count = Serial.readBytes((char *)drawingMemory, sizeof(drawingMemory));
  if (count != sizeof(drawingMemory)) {
    memset(drawingMemory, 0, sizeof(drawingMemory));
    leds.setPixel(0, 0xFF0000);
  }
  leds.show();
#else
  // expects data in R,G,B order
  delay(5);
  int count = Serial.readBytes((char *)pixelBuffer, sizeof(pixelBuffer));
  Serial.print("Read bytes: "); Serial.print(count);
  if (count != sizeof(pixelBuffer)) {
    memset(leds, 0, sizeof(leds));
    leds[i] = 0xFF0000;
    i = (i + 1) % (WIDTH*HEIGHT);
  } else {
    Serial.print("; pixel0="); Serial.print(pixelBuffer[0],DEC);
    Serial.print("; pixel1="); Serial.print(pixelBuffer[1],DEC);
    Serial.print("; pixel2="); Serial.print(pixelBuffer[2],DEC);
    for (int i=0; i<3*WIDTH*HEIGHT; i+=3) {
      leds[i/3] = (pixelBuffer[i] << 16) + (pixelBuffer[i+1] << 8) + pixelBuffer[i+2];
    }
  }
  Serial.println();
  FastLED.show();
#endif
}


