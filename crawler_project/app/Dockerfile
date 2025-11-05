# Python image - lite
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# System dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libxml2-dev \
    libxslt1-dev \
    zlib1g-dev \
    python3-dev \
    build-essential \
    libffi-dev \
    libssl-dev \
    && rm -rf /var/lib/apt/lists/*

#Install dependencies
COPY requirements.txt .
RUN pip install --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# Copy project into container
COPY scrapy.cfg .
COPY retail_crawler ./retail_crawler

# Default Command: run the tesco spider, output to results, save to MongoDB
CMD ["scrapy", "crawl", "tesco_spider"]
