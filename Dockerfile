FROM python:3.12-slim

# system deps: ffmpeg
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg ca-certificates \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . /app

RUN pip install --no-cache-dir -U pip \
    && pip install --no-cache-dir -e . yt-dlp gallery-dl

# example:
#   docker build -t socialdl .
#   docker run --rm -v "$PWD/downloads:/app/downloads" socialdl URL -o downloads
ENTRYPOINT ["socialdl"]
CMD ["--help"]
