FROM python:3.13-slim
WORKDIR /app
ENV POETRY_VIRTUALENVS_CREATE=false
RUN python -m pip install --no-cache-dir "poetry>=2,<3"
COPY pyproject.toml poetry.lock ./
RUN poetry install --only main --no-root --no-interaction
COPY README.md alembic.ini ./
COPY src/ ./src/
COPY migrations/ ./migrations/
RUN poetry install --only-root --no-interaction
USER 65534:65534
EXPOSE 8000
CMD ["uvicorn", "shipments_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
