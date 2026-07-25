import time

AL5887 = 0x30

# Need to re-map the LEDs because they're wired up weirdly to the chip
# This happens _after_ any other LED-based modifiers
led_map = [
    # Outer band, first half
    0, 1, 2, 3, 4, 5, 6, 7, 8, 9,
    # Outer band, second half
    27, 28, 29, 30, 31, 32, 33, 34, 35,
    # Middle band, first half
    10, 11, 12, 13, 14, 15,
    # Middle band, second half
    21, 22, 23, 24, 25, 26,
    # Inner band, first half
    16, 17, 18,
    # Inner band, second half
    19, 20,
]

OUTER  = 4
MIDDLE = 64
INNER  = 2

NUM_PORTS = 6

# Number of LEDs in each concentric band of a petal
OUTER_COUNT  = 19
MIDDLE_COUNT = 12
INNER_COUNT  = 5

# Band boundaries within the flat 0..35 LED index space used by led()/led_map
OUTER_START  = 0
MIDDLE_START = OUTER_START + OUTER_COUNT
INNER_START  = MIDDLE_START + MIDDLE_COUNT
TOTAL_COUNT  = INNER_START + INNER_COUNT

led_brightness = (
    [OUTER] * OUTER_COUNT + [MIDDLE] * MIDDLE_COUNT + [INNER] * INNER_COUNT
)


class Petals:

    def __init__(self):
        self.petals = [None] * NUM_PORTS

    def set_petal(self, petal, num):
        self.petals[num] = petal
        self._setup_pins(num)

    def remove_petal(self, num):
        self.petals[num] = None

    def _setup_pins(self, port):
        gpio = self.petals[port]
        ls_a, ls_b, ls_c = gpio.ls_pin[0], gpio.ls_pin[1], gpio.ls_pin[2]
        ls_c.init(ls_c.IN)
        ls_b.init(ls_b.OUT)
        ls_b.off()        # RSTn LOW: assert hardware reset
        ls_a.init(ls_a.OUT)
        ls_a.off()        # EN LOW: disable during reset
        time.sleep_ms(10)
        ls_b.on()         # RSTn HIGH: release reset
        ls_a.on()         # EN HIGH: enable → triggers INITIALIZATION (register reset)
        time.sleep_ms(50) # wait for INITIALIZATION to complete → chip reaches STANDBY
        self._send(port, 0x00, 0x40)
        time.sleep_ms(50)

        self.brightness(5)

    # Brightness setting, 0-64.  Uses the 0x66 register on the AL5887
    def brightness(self, brt):
        b = 0
        if brt > 63:
            b = 31
        elif brt > 31:
            b = brt - 32
        else:
            b = brt + 32

        for petal in range(NUM_PORTS):
            self._send(petal, 0x66, b)

    def all_led_off(self):
        self.all_led_outer_off()
        self.all_led_middle_off()
        self.all_led_inner_off()

    def all_led_on(self):
        self.all_led_outer_on()
        self.all_led_middle_on()
        self.all_led_inner_on()

    def all_led_outer_on(self):
        for p in range(NUM_PORTS):
            self.led_outer_on(p)

    def all_led_outer_off(self):
        for p in range(NUM_PORTS):
            self.led_outer_off(p)

    def all_led_middle_on(self):
        for p in range(NUM_PORTS):
            self.led_middle_on(p)

    def all_led_middle_off(self):
        for p in range(NUM_PORTS):
            self.led_middle_off(p)

    def all_led_inner_on(self):
        for p in range(NUM_PORTS):
            self.led_inner_on(p)

    def all_led_inner_off(self):
        for p in range(NUM_PORTS):
            self.led_inner_off(p)

    def one_led_on(self, i):
        for p in range(NUM_PORTS):
            self.led_on(p, i)

    def one_led_off(self, i):
        for p in range(NUM_PORTS):
            self.led_off(p, i)

    def _band_on(self, port, start, count):
        for i in range(start, start + count):
            self.led_on(port, i)

    def _band_off(self, port, start, count):
        for i in range(start, start + count):
            self.led_off(port, i)

    def led_outer_on(self, port):
        self._band_on(port, OUTER_START, OUTER_COUNT)

    def led_outer_off(self, port):
        self._band_off(port, OUTER_START, OUTER_COUNT)

    def led_middle_on(self, port):
        self._band_on(port, MIDDLE_START, MIDDLE_COUNT)

    def led_middle_off(self, port):
        self._band_off(port, MIDDLE_START, MIDDLE_COUNT)

    def led_inner_on(self, port):
        self._band_on(port, INNER_START, INNER_COUNT)

    def led_inner_off(self, port):
        self._band_off(port, INNER_START, INNER_COUNT)

    def led_on(self, port, num):
        self.led(port, num, 0xff)

    def led_off(self, port, num):
        self.led(port, num, 0)

    def led(self, port, num, brightness, modulation=True):
        if modulation:
            brightness = int((brightness / 0xff) * led_brightness[num])
        actual_num = led_map[num]
        addr = 0x14 + actual_num  # From the AL5887 datasheet, the individual LED control starts at 0x14
        self._send(port, addr, brightness)

    def _send(self, port, addr, data):
        if not self.petals[port]:
            return
        try:
            self.petals[port].i2c.writeto(AL5887, bytes([addr, data]))
        except Exception as e:
            print(f"Sending failed: addr [{addr}] data [{data}]")
            print(e)

