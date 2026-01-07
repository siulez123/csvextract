FROM python:3.11-slim

WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY main.py .
COPY templates/ templates/

# Expose port (Railway will set PORT env var)
EXPOSE 8000

# Run the application
CMD ["python", "main.py"]

