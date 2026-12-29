# Waveshare Pico LCD 1.3 240x240
from machine import Pin, SPI
import st7789 as st7789

def config():
    display = st7789.ST7789(
        SPI(1, baudrate=40000000, polarity=0, sck=Pin(40), mosi=Pin(41),  miso=None),
        240,
        240,
        reset=Pin(42, Pin.OUT),
        cs=Pin(39, Pin.OUT),
        dc=Pin(38, Pin.OUT),
        rotations=[(0x80, 240, 240, 0, 80)],
        rotation=0,
        inversion=True
    )

    display.madctl(0x80)
    display.offset(0, 80)
    display.init()

    return display
