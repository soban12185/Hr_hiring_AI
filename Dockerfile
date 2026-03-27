FROM python:3.13-slim

WORKDIR /app

# System dependencies for PDF parsing and building
RUN apt-get update && apt-get install -y \
    build-essential \
    libpoppler-cpp-dev \
    pkg-config \
    python3-dev \
    default-libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Create directories
RUN mkdir -p uploads qdrant_data

# Dummy echo to force breaking Docker Cache for code copy
RUN echo "Fresh code copy version 3"

COPY . .

# Expose port for FastAPI
EXPOSE 8000
