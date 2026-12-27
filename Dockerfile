# Use a lightweight Python base image
FROM python:3.12-slim

# Configure Python runtime
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Application configuration
ENV APP_VERSION=1.0.0
ENV ENVIRONMENT=container

# Set working directory
WORKDIR /app

# Install dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Create a non-root application user
RUN useradd --create-home --uid 10001 shipflow

# Copy application source code
COPY app/ ./app/

# Run application without root privileges
USER shipflow

# Document application port
EXPOSE 8000

# Configure container health monitoring
HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"]

# Start FastAPI application
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]