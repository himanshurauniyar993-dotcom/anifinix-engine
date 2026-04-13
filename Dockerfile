FROM python:3.9

# System updates aur FFmpeg install karna
RUN apt-get update && apt-get install -y ffmpeg

WORKDIR /app
COPY . .
RUN pip install -r requirements.txt

# Engine ko start karne ki command
CMD ["python", "app.py"]
