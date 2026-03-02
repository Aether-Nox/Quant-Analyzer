FROM python:3.11-slim

WORKDIR /app
# Install C-compilers required for building pyzmq
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    pkg-config \
    libzmq3-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./src ./src

CMD ["python", "src/main.py"]