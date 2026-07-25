import asyncio
import random

from ..led import OUTER_COUNT, MIDDLE_COUNT, INNER_COUNT, OUTER_START, MIDDLE_START, INNER_START, NUM_PORTS

NAME = "Twinkle"
# Based on confetti.py

# Each LED is addressed per-port here (band count/offset * NUM_PORTS), unlike
# confetti's one_led_on/off which mirrors the same LED across all ports.
band_count = {
    0: OUTER_COUNT * NUM_PORTS,
    1: MIDDLE_COUNT * NUM_PORTS,
    2: INNER_COUNT * NUM_PORTS,
}

band_offset = {
    0: OUTER_START * NUM_PORTS,
    1: MIDDLE_START * NUM_PORTS,
    2: INNER_START * NUM_PORTS,
}

async def anim(petals):
    # clean sheet to start
    petals.all_led_off()
    active_leds = {}
    active_leds_age = {}

    # main loop
    new = 10
    while(True):
        await asyncio.sleep_ms(5)
        new -= 1
        if new == 0:
            led_random(petals, active_leds, active_leds_age)
            new = 5 + random.randint(0, 10)
        decay(petals, active_leds, active_leds_age)

def led_random(petals, active_leds, active_leds_age):
    # pick a band (outer, middle, inner)
    band = random.randint(0,2)
    # pick an LED
    led = random.randint(0, band_count[band] - 1) + band_offset[band]

    active_leds[led] = 40 + random.randint(0, 80) # TTL
    active_leds_age[led] = active_leds[led]

def decay(petals, active_leds, active_leds_age):
    # reduce TTL, turn off and delist if zero
    for led in list(active_leds):
        active_leds[led] -= 1

        if active_leds[led] < 1:
            del active_leds[led]
            port = led % NUM_PORTS
            led_num = int(led / NUM_PORTS)
            petals.led_off(port, led_num)
        else:
            brightness = int((active_leds[led] / active_leds_age[led]) * 0x80)
            port = led % NUM_PORTS
            led_num = int(led / NUM_PORTS)
            petals.led(port, led_num, brightness, modulation=False)
