FROM python:3.11-slim

WORKDIR /app

# Install system dependencies required for database drivers and compilation
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements file first to leverage Docker cache
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code into a directory named 'backend'
COPY . /app/backend

# Set pythonpath so both 'import backend.something' and 'import models' work
ENV PYTHONPATH=/app:/app/backend

# Expose the port FastAPI runs on
EXPOSE 8000

# Command to run the application
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
