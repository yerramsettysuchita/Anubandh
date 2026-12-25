# Runs on any container host. Settings come from the environment, never from a file in the image.
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Hugging Face runs containers as user 1000: https://huggingface.co/docs/hub/spaces-sdks-docker
RUN useradd --create-home --uid 1000 user
USER user
WORKDIR /home/user/backend

ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never PYTHONUNBUFFERED=1

COPY --chown=user pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project --no-cache

COPY --chown=user app ./app

EXPOSE 7860
# Hosts choose the port with PORT, and the app to run with APP_MODULE.
ENV PORT=7860 APP_MODULE=app.main:app
CMD ["sh", "-c", "exec .venv/bin/uvicorn $APP_MODULE --host 0.0.0.0 --port $PORT --no-access-log"]
