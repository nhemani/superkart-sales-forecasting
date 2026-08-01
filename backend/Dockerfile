# Use a minimal base image with Python 3.11 (compatible with the Colab runtime used to serialize the model)
FROM python:3.11-slim

# Set the working directory inside the container to /app
WORKDIR /app

# Copy all files from the current directory on the host to the container's /app directory
COPY . .

# Install Python dependencies listed in requirements.txt
RUN pip3 install --no-cache-dir -r requirements.txt

# Cloud Run injects the PORT environment variable (default 8080);
# the fallback 7860 keeps the image compatible with Hugging Face Docker Spaces too
EXPOSE 8080

# Serve the Flask app with gunicorn (production WSGI server)
CMD exec gunicorn --bind 0.0.0.0:${PORT:-7860} --workers 1 --timeout 120 app:app
