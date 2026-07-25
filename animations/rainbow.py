import asyncio

from ..led import OUTER_COUNT, MIDDLE_COUNT, INNER_COUNT, OUTER_START, MIDDLE_START, INNER_START

NAME = "Rainbows"

async def anim(petals):
    t1 = asyncio.create_task(band_loop(petals, OUTER_COUNT, OUTER_START, tail_size=10))
    t2 = asyncio.create_task(band_loop(petals, MIDDLE_COUNT, MIDDLE_START, tail_size=4))
    t3 = asyncio.create_task(band_loop(petals, INNER_COUNT, INNER_START, tail_size=2))
    try:
        await asyncio.gather(t1, t2, t3)
    finally:
        t1.cancel()
        t2.cancel()
        t3.cancel()

async def band_loop(petals, num_leds, offset, tail_size):
    while True:
        for i in range(num_leds * 6):

            led = i % num_leds
            port = int(i/num_leds)
            petals.led_on(port, offset + num_leds-1-led)

            i_off = i - tail_size
            if i_off < 0:
                i_off = (num_leds*6) + i_off
            led = i_off % num_leds
            port = int(i_off/num_leds)
            petals.led_off(port, offset + num_leds-1-led)

            await asyncio.sleep_ms(20)
