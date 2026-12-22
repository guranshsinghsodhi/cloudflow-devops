# 1. Start from an official, small Python image
FROM python:3.12-slim

# 2. All following commands run inside /app in the container
WORKDIR /app

# 3. Install dependencies first (cached unless requirements.txt changes)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy the application code
COPY app.py .

# Record which commit this image was built from (shown by /api/health)
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION

# 5. Run as a normal user, not root (security best practice)
RUN useradd --create-home appuser
USER appuser

# 6. Document the port and start the production server
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "app:app"]