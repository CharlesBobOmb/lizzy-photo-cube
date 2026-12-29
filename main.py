import asyncio
from display_controller import display_loop
from image_handler import ImageHandler
from webserver import server

import network
import machine
import os
from time import sleep
import ugit
import tft_config
import vga2_16x32 as font
from st7789 import ST7789

def draw_centered(t, font, display: ST7789):
	display.text(font, t,
		round(display.width() / 2 - (len(t) / 2 * font.WIDTH)),
		round(display.height() / 2 - font.HEIGHT / 2))

display = tft_config.config()
if machine.reset_cause() == machine.SOFT_RESET:
	draw_centered(":(", font, display)
	print("[!!] Soft reset, possible crash; waiting 5 seconds")
	sleep(5)

draw_centered("[---]", font, display)
try:
	network.hostname("lizzy")
	net = ugit.wificonnect()
	draw_centered("[\x01--]", font, display)
	chg = ugit.check_for_updates(isconnected=True)
	if chg['new'] or chg['changed'] or chg['deleted']:
		draw_centered("[\x01\x01-]", font, display)
		ugit.safe_pull_all(isconnected=True)
		draw_centered("[\x02\x02\x02]", font, display)
		sleep(3)
		machine.reset()
	draw_centered("[\x02\x02\x02]", font, display)
except:
	draw_centered("[-!-]", font, display)
	sleep(2)

draw_centered("\x03 \x03 \x03", font, display)
sleep(1)

card = machine.SDCard(slot=1, cmd=machine.Pin(18), sck=machine.Pin(21), data=[machine.Pin(16)])
os.mount(card, "/img")

image_handler = ImageHandler()

async def main():
	await asyncio.gather(server.run_app(image_handler), asyncio.create_task(display_loop(display, image_handler)))

asyncio.run(main())
