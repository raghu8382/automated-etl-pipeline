FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY pipeline.py orders.csv ./
ENTRYPOINT ["python", "pipeline.py"]
CMD ["orders.csv"]
