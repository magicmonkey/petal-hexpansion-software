import asyncio
import math
import imu

NAME = "Spirit level"

OUTER_LEDS = 114        # 19 LEDs × 6 ports
TILT_THRESHOLD = 0.0    # minimum g magnitude to show a directional indicator
WIDTH_MIN = 3           # indicator LEDs when badge is near-vertical
WIDTH_MAX = 114         # indicator LEDs when badge is near-flat
Z_MIN = 3.0             # z below this → minimum width
Z_MAX = 9.0             # z above this → maximum width

async def anim(petals):

    while True:
        (x, y, z) = imu.acc_read()

        # x, y are the badge-plane components of gravity.
        # The bubble (highest point) is in the direction opposite to gravity's
        # horizontal pull, so we negate both axes.
        magnitude = math.sqrt(x * x + y * y)

        if magnitude > TILT_THRESHOLD:
            # Angle of the high point, in [-pi, pi]
            angle = math.atan2(-y, x)
            # Map to LED index 0..113.  atan2 returns 0 at +x axis;
            # adding pi shifts the range to [0, 2*pi] before scaling.
            led_center = int(((angle + math.pi) / (2 * math.pi)) * OUTER_LEDS) % OUTER_LEDS

            t = max(0.0, min(1.0, (abs(z) - Z_MIN) / (Z_MAX - Z_MIN)))
            half = int((WIDTH_MIN + t * (WIDTH_MAX - WIDTH_MIN)) / 2)

            petals.all_led_outer_off()

            for offset in range(-half, half + 1):
                led_idx = (led_center + offset) % OUTER_LEDS
                port = led_idx // 19
                led_num = 18 - (led_idx % 19)
                petals.led_on(port, led_num)

        await asyncio.sleep_ms(20)

