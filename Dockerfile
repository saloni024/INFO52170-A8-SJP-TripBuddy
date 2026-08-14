FROM python:3.12-slim

WORKDIR /app

# Install dependencies first for better layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

EXPOSE 5000

ENV FLASK_APP=app.py

# Run with gunicorn in production mode
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
