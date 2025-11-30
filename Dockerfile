FROM python:3.11-slim

WORKDIR /app

# System deps for pyautogui on Linux (X11 + screenshot)
RUN apt-get update && apt-get install -y \
    python3-tk \
    python3-dev \
    scrot \
    libx11-6 \
    libxtst6 \
    libxrender1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# default port
EXPOSE 5000

# DISPLAY default (override in container/stack if needed)
ENV DISPLAY=:0

CMD ["python", "app.py"]
