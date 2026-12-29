import os
import asyncio

class ImageHandler:
	def __init__(self, image_path="/img"):
		self.image_path = image_path
		self.images = os.listdir(image_path)
		self.lock = asyncio.Lock()

	def register(self, id):
		self.images.append(f"{id}.jpg")

	async def delete(self, id):
		os.remove(f"{self.image_path}/{id}.jpg")
		self.images.remove(f"{id}.jpg")
