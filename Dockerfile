FROM python:3.11
COPY --from=ghcr.io/astral-sh/uv:0.9.7 /uv /usr/local/bin/uv
WORKDIR /usr/src/lazarus
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-cache --no-python-downloads --python /usr/local/bin/python3
COPY server/ server/
ENV PATH="/usr/src/lazarus/.venv/bin:$PATH"
EXPOSE 80
CMD [ "waitress-serve", "--port=80", "server.app:app" ]
