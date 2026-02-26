FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements_bonus.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements_bonus.txt

# Copy application files
COPY . .

# Create necessary directories
RUN mkdir -p data outputs

# Expose port for FastAPI
EXPOSE 8000

# Default command (can be overridden by docker-compose)
CMD ["uvicorn", "main_with_bonus:app", "--host", "0.0.0.0", "--port", "8000"]
