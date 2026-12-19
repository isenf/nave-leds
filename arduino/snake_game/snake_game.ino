// ============================================================
// Project:     Nave Leds - Escape Room UTFPR-CP
// Author:      D. Fabro
// Date:        Dec 2026
// ============================================================
// OBJECTIVE
//  Only snake game code. This file contains general configs
//  for the LED strips.

#include "config.h"
#include <FastLED.h>

// basic strip setup
LEDStrip<pin_leds[0], TOTAL_LEDS> stripA(name_leds[0]);
LEDStrip<pin_leds[1], TOTAL_LEDS> stripB(name_leds[1]);
LEDStrip<pin_leds[2], TOTAL_LEDS> stripC(name_leds[2]);
LEDStrip<pin_leds[3], TOTAL_LEDS> stripD(name_leds[3]);
LEDStrip<pin_leds[4], TOTAL_LEDS> stripE(name_leds[4]);
LEDStrip<pin_leds[5], TOTAL_LEDS> stripF(name_leds[5]);

StripBase *strips[] = {&stripA, &stripB, &stripC, &stripD, &stripE, &stripF};

#define V_DIAG (LEDS_DIAG-1)
#define V_LAT_START (LEDS_DIAG)
#define V_LAT_END (TOTAL_LEDS-1)
#define MAX_SNAKE 50 // can be another value, like (NUM_STRIPS*TOTAL_LEDS) to all leds.
#define STEP_MS 160
#define LED_BRIGHTNESS 150

inline uint16_t encode(uint8_t s, uint8_t i){
    return s*TOTAL_LEDS+i;
}

inline uint8_t node_strip(uint16_t n){
    return n/TOTAL_LEDS;
}

inline uint8_t node_idx(uint16_t n){
    return n%TOTAL_LEDS;
}

// state variables
uint16_t snake[MAX_SNAKE];
uint8_t snake_len = 0;
uint16_t food_node = 0, score = 0;
int16_t desired_vx = 100, desired_vy = 0;
bool game_over = false;
unsigned long last_step = 0;

// direction vectors
const uint8_t dir_vx[NUM_STRIPS] = {100, 50, -50, -100, -50, 50}; // cos
const uint8_t dir_vy[NUM_STRIPS] = {0, 87, 87, 0, -87, -87}; // sin


void setup(){
    Serial.begin(9600);
    for(int i=0; i<NUM_STRIPS; i++){
        strips[i]->begin();
        strips[i]->setBrightness(LED_BRIGHTNESS);
        strips[i]->fill(CRGB::Black);
    }
    FastLED.show();
    randomSeed(analogRead(A0));
}

void loop(){
    
}
