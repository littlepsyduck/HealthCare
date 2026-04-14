FROM python:3.11-slim

WORKDIR /app

# For FAISS and ML libs
RUN apt-get update && apt-get install -y build-essential libopenblas-dev

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
