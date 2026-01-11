FROM python:3.11-slim

WORKDIR /app

# Install system dependencies for lxml and cryptography if needed
# (python-slim usually needs build-essential for some wheels, but pure python wheels availability is good these days)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libxml2-dev \
    libxslt-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose port 8001 (Org is 8000, Identity is 3001)
EXPOSE 8001

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8001"]
