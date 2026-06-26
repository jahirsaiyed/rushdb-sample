FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml .
COPY src/ src/
COPY seed.py .

RUN pip install --no-cache-dir .

# Seed the database on first run
RUN python seed.py

EXPOSE 8001

CMD ["uvicorn", "ecommerce.main:app", "--host", "0.0.0.0", "--port", "8001"]
