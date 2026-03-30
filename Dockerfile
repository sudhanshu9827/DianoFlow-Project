# Use Python 3.11.9 as the base image
FROM python:3.11.9

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Set working directory
WORKDIR /app

# Install dependencies separately to optimize caching
COPY requirements.txt .
RUN pip install --upgrade pip && pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Set the default command to start Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "protocol.wsgi:application"]
