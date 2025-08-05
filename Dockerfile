# Advanced YouTube Video Creator Dockerfile
# Multi-stage build for optimized production deployment

# Stage 1: Base image with system dependencies
FROM ubuntu:22.04 as base

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Install system dependencies
RUN apt-get update && apt-get install -y \
    python3.10 \
    python3.10-dev \
    python3-pip \
    ffmpeg \
    imagemagick \
    curl \
    wget \
    git \
    && rm -rf /var/lib/apt/lists/*

# Create app directory
WORKDIR /app

# Stage 2: Python dependencies
FROM base as python-deps

# Copy requirements file
COPY requirements.txt .

# Install Python dependencies
RUN pip3 install --no-cache-dir -r requirements.txt

# Stage 3: Application
FROM base as app

# Copy Python dependencies from previous stage
COPY --from=python-deps /usr/local/lib/python3.10/dist-packages /usr/local/lib/python3.10/dist-packages
COPY --from=python-deps /usr/local/bin /usr/local/bin

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p \
    .database \
    .logs/gpt_logs \
    .logs/google_ai_logs \
    temp \
    videos \
    app/static \
    app/templates

# Set permissions
RUN chmod +x runAdvancedVideoCreator.py

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=30s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Default command
CMD ["python3", "runAdvancedVideoCreator.py"]

# Stage 4: Development (optional)
FROM app as development

# Install development dependencies
RUN pip3 install --no-cache-dir \
    pytest \
    pytest-asyncio \
    pytest-cov \
    black \
    flake8 \
    mypy

# Development command
CMD ["python3", "runAdvancedVideoCreator.py", "--dev"]