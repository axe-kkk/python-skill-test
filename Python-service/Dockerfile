# Student PDF Report microservice
FROM python:3.12-slim

# Avoid .pyc files and buffer stdout/stderr (better container logs)
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# ReportLab ships manylinux wheels, so no system build deps are required.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

EXPOSE 8000

# Note: inside a container "localhost" is the container itself. To reach a Node.js
# backend running on the host, set NODE_API_URL=http://host.docker.internal:5007
# (Docker Desktop) or use a shared Docker network / compose service name.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
