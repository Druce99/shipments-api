FROM python:3.13-slim
WORKDIR /app


RUN python -m pip install --no-cache-dir "poetry>=2,<3"


COPY pyproject.toml poetry.lock README.md ./
COPY src/ ./src/

RUN poetry install --only main --no-interaction

EXPOSE 8000
CMD ["poetry", "run", "uvicorn", "shipments_api.main:app", "--host", "0.0.0.0", "--port", "8000"]