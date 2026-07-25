import asyncio

NAME = "Alert"

async def anim(petals):
    for i in range(3):
        petals.all_led_on()
        await asyncio.sleep_ms(300)
        petals.all_led_off()
        await asyncio.sleep_ms(300)


