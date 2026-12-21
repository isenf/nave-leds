// ============================================================
// Project:     Nave Leds - Escape Room UTFPR-CP
// Author:      D. Fabro
// Date:        Dec 2026
// ============================================================
// OBJECTIVE
//  Only snake game code. This file contains the game logic.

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
    reset_game();
    render();
    last_step = millis();
}


void loop(){
    if (Serial.available()) {
        switch (Serial.read()) {
            case 'w': case 'W':
                desired_vx = 0;
                desired_vy = 100;
                break;
            case 's': case 'S':
                desired_vx = 0;
                desired_vy = -100;
                break;
            case 'a': case 'A':
                desired_vx = -100;
                desired_vy = 0;
                break;
            case 'd': case 'D':
                desired_vx = 100;
                desired_vy = 0;
                break;
            case 'r': case 'R':
                reset_game();
                render();
                last_step = millis();
                return;
        }
    }
    if(millis() - last_step >= STEP_MS){
        last_step = millis();
        step_game();
        render();
    }
}


// compute the neighbors of a given node
uint8_t get_neighbors(uint16_t node, uint16_t* out){
    uint8_t s = node_strip(node), i = node_idx(node), n=0;
    if(i>0)
        out[n++] = encode(s, i-1);
    if(i < TOTAL_LEDS-1)
        out[n++] = encode(s, i+1);
    if(i==0)    // center
        for(uint8_t k=0; k< NUM_STRIPS; k++)
            if(k != s)
                out[n++] = encode(k, 0);
    uint8_t prev_s = (s+NUM_STRIPS-1) % NUM_STRIPS;
    uint8_t next_s = (s + 1) % NUM_STRIPS;
    
    if(i == V_DIAG){
        out[n++] = encode(s, V_LAT_START);
        out[n++] = encode(prev_s, V_LAT_END);
    }
    if(i == V_LAT_START){
        out[n++] = encode(s, V_DIAG);
        out[n++] = encode(prev_s, V_LAT_END);
    }
    if(i == V_LAT_END){
        out[n++] = encode(next_s, V_DIAG);
        out[n++] = encode(next_s, V_LAT_START);
    }
    return n;
}

int8_t get_direction_idx(uint16_t cur, uint16_t cand){
    uint8_t cs = node_strip(cur), ci = node_idx(cur);
    uint8_t ns = node_strip(cand), ni = node_idx(cand);
    uint8_t prev_ns = (ns+NUM_STRIPS-1)%NUM_STRIPS;
    if(cs == ns){
        if(ni > ci)
            return (ni <= V_DIAG) ? ns : (ns+2)%NUM_STRIPS;
        else
            return (ci <= V_DIAG)? (ns+3)%NUM_STRIPS: (ns + 4)/NUM_STRIPS;
    }
    if(ci==0 && ni==0)
        return ns;
    if(ci == 0 && ni == 1)
        return ns;
    if(ni == 0 && ci==1)
        return (cs+3)%6;
    if (ni == V_LAT_START && (ci == V_DIAG || (cs == prev_ns && ci == V_LAT_END))) 
        return (ns + 2) % 6;
    if (ni == V_LAT_END && (ci == V_DIAG || ci == V_LAT_START))
        return (ns + 4) % 6;
    if (ni == V_DIAG && (ci == V_LAT_START || ci == V_LAT_END))
        return (ns + 3) % 6;
    return ns;
}

int16_t alignment(uint8_t dir_idx){
    return (int16_t)dir_vx[dir_idx]*desired_vx+(int16_t)dir_vy[dir_idx]*desired_vy; 
}

bool spawn_food(){
    const uint16_t total = NUM_STRIPS*TOTAL_LEDS;
    if(snake_len >= total) return false;
    for(uint8_t t = 0; t<10; t++){
        uint16_t cand = random(total);
        bool occupied = false;
        for(uint16_t i=0; i<snake_len; i++){
            if(snake[i] == cand){
                occupied = true; 
                break;
            }
        }
        if(!occupied){
            food_node = cand;
            return true;
        }
    }
    for(uint16_t n=0; n< total; n++){
        bool occupied = false;
        for(uint16_t i=0; i<snake; i++){
            if(snake[i] == n){
                occupied = true;
                break;
            }
        }
        if(!occupied){
            food_node = n;
            return true;
        }
    }
    return false;
}

void reset_game(){
    snake[0] = encode(0, 4);
    snake[1] = encode(0, 3);
    snake[2] = encode(0, 2);
    snake[3] = encode(0, 1);
    snake_len=4;
    score =0;
    game_over = false;
    desired_vx = 100;
    desired_vy = 0;
    spawn_food();
}

void step_game(){
    if(game_over)
        return;
    uint16_t head = snake[0];
    uint16_t neck = (snake_len > 1) ? snake[1] : 0xFFFF;
    uint16_t nb[10];
    uint8_t n = get_neighbors(head, nb);
    int16_t best_sc = -30000;
    uint16_t best_node = 0xFFFF;
    for(uint8_t i = 0; i< n; i++){
        if(nb[i] == neck)
            continue;
        int8_t d = get_direction_idx(head, nb[i]);
        if(d < 0) 
            continue;
        uint16_t sc = alignment(d);
        if(sc > best_sc){
            best_sc = sc;
            best_node = nb[i];
        }
    }

    if(best_node == 0xFFFF){
        game_over = true;
        return;
    }
    for(uint8_t i =1; i < snake_len-1; i++){
        if(snake[i] == best_node){
            game_over = true;
            return;
        }
    }

    bool ate = (best_node == food_node);
    if(ate){
        if(snake < MAX_SNAKE){
            for(uint8_t i = snake_len; i > 0; i--){
                snake[i] = snake[i-1];
            }
            snake[0] = best_node;
            snake_len++;
        }
        score += 10;
        if(!spawn_food()){
            game_over = true;
            return;
        }
    } else{
        for(uint8_t i = snake_len-1; i > 0; i--){
                snake[i] = snake[i-1];
            }
            snake[0] = best_node;
    }
    Serial.print("head="); Serial.print(node_strip(best_node));
    Serial.print(","); Serial.print(node_idx(best_node));
    Serial.print(" len="); Serial.print(snake_len);
    Serial.print(" score="); Serial.println(score);
    
}

void render(){
    for(int i = 0; i < NUM_STRIPS; i++){
        strips[i]->fill(CRGB::Black);
    }
    if(game_over){
        for (int i = 0; i < NUM_STRIPS; i++){
            strips[i]->fill(CRGB::Red);
        }
        FastLED.show(); 
        return;
    }
    strips[node_strip(food_node)]->setPixel(node_idx(food_node), CRGB::Red);
    for(uint8_t i =0; i< snake_len; i++){
        strips[node_strip(snake[i])]->setPixel(node_idx(snake[i]), 
        (i==0)?CRGB::Cyan : CRGB::Green);
    
    FastLED.show();
    }
}
