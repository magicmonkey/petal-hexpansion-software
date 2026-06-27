import asyncio
import random

NAME = "Twinkle"
# Based on confetti.py

INNER_BAND_COUNT = 5 * 6
MIDDLE_BAND_COUNT = 12 * 6
OUTER_BAND_COUNT = 19 * 6

band_count = {
    0: OUTER_BAND_COUNT,
    1: MIDDLE_BAND_COUNT,
    2: INNER_BAND_COUNT,
}

band_offset = {
    0: 0,
    1: OUTER_BAND_COUNT,
    2: OUTER_BAND_COUNT + MIDDLE_BAND_COUNT,
}

active_leds = {}
active_leds_age = {}

async def anim(petals):
    # clean sheet to start
    petals.all_led_off()

    # main loop
    new = 10
    while(True):
        await asyncio.sleep_ms(5)
        new -= 1
        if new == 0:
            led_random(petals)
            new = 5 + random.randint(0, 10)
        decay(petals)

def led_random(petals):
    # pick a band (outer, middle, inner)
    band = random.randint(0,2)
    # pick an LED
    led = random.randint(0, band_count[band] - 1) + band_offset[band]

    active_leds[led] = 40 + random.randint(0, 80) # TTL
    active_leds_age[led] = active_leds[led]

def decay(petals):
    # reduce TTL, turn off and delist if zero
    for led in list(active_leds):
        active_leds[led] -= 1

        if active_leds[led] < 1:
            del active_leds[led]
            port = led % 6
            led_num = int(led / 6)
            petals.led_off(port, led_num)
        else:
            brightness = int((active_leds[led] / active_leds_age[led]) * 0x80)
            port = led % 6
            led_num = int(led / 6)
            petals.led(port, led_num, brightness, modulation=False)

