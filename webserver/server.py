from image_handler import ImageHandler
from microdot import Microdot, send_file, Request
from microdot.multipart import with_form_data, FormDataIter, FileUpload
import asyncio
import os
import binascii

Request.max_content_length = 1024 * 1024 * 6  # 1 MB
Request.max_body_length = 1024 * 1024 * 6

def make_id():
	return binascii.hexlify(os.urandom(24)).decode()

def bytes_to_storage(bytes):
	kb = bytes / 1000
	if kb < 1000:
		return f"{kb:.3g}KB"
	elif kb < 1000 * 1000:
		return f"{kb / 1000:.3g}MB"
	else:
		return f"{(kb / 1000 / 1000):.3g}GB"

async def run_app(image_handler: ImageHandler):
	app = Microdot()

	@app.route('/')
	async def main(_):
		return send_file("/webserver/index.html")

	@app.route("/images", methods=["GET"])
	async def all_images(_):
		return [x[:-4] for x in image_handler.images]

	@app.route("/images/<id>")
	async def get_image(_, id):
		print(f"GET /images/{id}")

		if not f"{id}.jpg" in image_handler.images:
			return "Not found", 404
		return send_file(f"/img/{id}.jpg")

	@app.route("/images", methods=["POST"])
	@with_form_data
	async def upload_image(req):
		ids = []
		for file in req.files.values():
			f = file[0]
			buf = await f.read()
			if buf[:3] != b"\xff\xd8\xff":
				return "Invalid format", 415
			id = make_id()
			with open(f"/img/{id}.jpg", "w+") as out:
				out.write(buf)

			ids.append(id)
			image_handler.register(id)

		return ids, 201


	@app.route("/images/<id>", methods=["DELETE"])
	async def delete_image(_, id):
		if not f"{id}.jpg" in image_handler.images:
			return "Not found", 404

		await image_handler.delete(id)
		return 200

	@app.route("/stats")
	async def stats(_):
		stats = os.statvfs(image_handler.image_path)
		total = stats[1] * stats[2]
		free = stats[1] * stats[3]
		used = total - free
		return { "total": bytes_to_storage(total), "used": bytes_to_storage(used), "number": len(image_handler.images)}

	server = asyncio.create_task(app.start_server(port=80))
	await server
