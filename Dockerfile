# syntax=docker/dockerfile:1

FROM python:3.12.16-slim-bookworm@sha256:98cf8a2fa29362c1e5e12f3dd2f8c664a983f97a1cb73b6f068ce8c10ff80fc2 AS build

ENV POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=true \
    POETRY_VIRTUALENVS_CREATE=true \
    POETRY_CACHE_DIR=/tmp/poetry-cache

WORKDIR /app

RUN pip install --no-cache-dir poetry==2.5.3

COPY pyproject.toml poetry.lock ./
RUN poetry install --only main --no-root

FROM python:3.12.16-slim-bookworm@sha256:98cf8a2fa29362c1e5e12f3dd2f8c664a983f97a1cb73b6f068ce8c10ff80fc2 AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

RUN addgroup --system django && adduser --system --ingroup django django

COPY --from=build --chown=django:django /app/.venv /app/.venv
COPY --chown=django:django --chmod=755 entrypoint.sh /usr/local/bin/entrypoint.sh
COPY --chown=django:django . .

USER django

EXPOSE 8000

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--access-logfile", "-", "--error-logfile", "-", "--no-control-socket"]
