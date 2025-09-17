import hashlib
import hmac
import os
import time
import subprocess
from pathlib import Path

from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status


class UploadView(APIView):
	def post(self, request, *args, **kwargs):
		video_file = request.FILES.get("file")
		if not video_file:
			return Response({"detail": "No file provided with key 'file'"}, status=status.HTTP_400_BAD_REQUEST)

		# Ensure media directory exists
		media_root: Path = Path(settings.MEDIA_ROOT)
		media_root.mkdir(parents=True, exist_ok=True)

		# Save uploaded video to media directory
		video_path = media_root / "uploaded.mp4"
		with open(video_path, "wb") as out:
			for chunk in video_file.chunks():
				out.write(chunk)

		# Extract thumbnail at 2 seconds using ffmpeg
		thumbnail_path = media_root / "thumbnail.jpg"
		ffmpeg_cmd = [
			"ffmpeg",
			"-y",
			"-ss", "2",
			"-i", str(video_path),
			"-frames:v", "1",
			"-q:v", "2",
			str(thumbnail_path),
		]
		try:
			subprocess.run(ffmpeg_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
		except FileNotFoundError:
			return Response({"detail": "ffmpeg not found. Please install ffmpeg."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
		except subprocess.CalledProcessError:
			return Response({"detail": "Failed to extract thumbnail using ffmpeg."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

		# Generate fake signed URL (simulate AWS S3)
		expires = int(time.time()) + 3600
		secret = b"fake-secret"
		path = "thumbnail.jpg"
		signature = hmac.new(secret, msg=f"{path}:{expires}".encode(), digestmod=hashlib.sha256).hexdigest()[:8]
		signed_url = f"https://fake-s3.awre.com/{path}?expires={expires}&sig={signature}"

		return Response({
			"thumbnail": "thumbnail.jpg",
			"signed_url": signed_url,
		})


