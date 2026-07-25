import asyncio
import random

from ..led import OUTER_COUNT, MIDDLE_COUNT, INNER_COUNT, OUTER_START, MIDDLE_START, INNER_START

NAME = "Confetti"

band_count = {
    0: OUTER_COUNT,
    1: MIDDLE_COUNT,
    2: INNER_COUNT,
}

band_offset = {
    0: OUTER_START,
    1: MIDDLE_START,
    2: INNER_START,
}

async def anim(petals):
    # clean sheet to start
    petals.all_led_off()
    active_leds = {}

    # main loop
    while(True):
        await asyncio.sleep_ms(100)
        led_random(petals, active_leds)
        decay(petals, active_leds)

def led_random(petals, active_leds):
    # pick a band (outer, middle, inner)
    band = random.randint(0,2)
    # pick an LED
    led = random.randint(0, band_count[band] - 1) + band_offset[band]

    # turn on the LED and add to the list
    petals.one_led_on(led)
    active_leds[led] = 5 + random.randint(0, 10) # TTL

def decay(petals, active_leds):
    # reduce TTL, turn off and delist if zero
    for led in list(active_leds):
        active_leds[led] -= 1
        if active_leds[led] < 1:
            del active_leds[led]
            petals.one_led_off(led)
