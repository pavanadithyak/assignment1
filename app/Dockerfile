
FROM python:3.11-slim
WORKDIR /app
# Try to copy requirements.txt from parent if not present in app/
COPY requirements.txt ./
RUN if [ ! -f requirements.txt ]; then cp ../requirements.txt ./; fi
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["python", "app.py"]
