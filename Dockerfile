FROM python:3.11-slim

# Install required system packages
# libglib2.0-0: pygame mixer module dependency (libgthread-2.0.so.0)
# libsdl2-mixer-2.0-0: SDL2 mixer (MP3 playback)
RUN apt-get update && apt-get install -y \
    libusb-1.0-0-dev \
    libasound2-dev \
    alsa-utils \
    git \
    libglib2.0-0 \
    libsdl2-mixer-2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Working directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Run main application
CMD ["python", "-m", "src.main"]
