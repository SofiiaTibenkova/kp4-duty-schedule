FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONIOENCODING=utf-8

WORKDIR /app

COPY duty_schedule/ ./duty_schedule/
COPY main.py ./

USER 10001:10001
CMD ["python", "main.py"]
