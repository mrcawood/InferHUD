FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY inferhud_gpu_exporter/ ./inferhud_gpu_exporter/

EXPOSE 9101

CMD ["python", "-m", "inferhud_gpu_exporter.main"]
