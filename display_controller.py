import asyncio

import machine
from image_handler import ImageHandler

async def display_loop(display, image_handler: ImageHandler):
	c = 0
	while True:
		num_images = len(image_handler.images)
		if num_images == 0:
			await asyncio.sleep(0.1)
			continue

		c += 1
		if c > num_images - 1:
			c = 0

		async with image_handler.lock:
			display.jpg(f"/img/{image_handler.images[c]}", 0, 0)

		await asyncio.sleep(8)
