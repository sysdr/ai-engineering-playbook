# Spoke as one container. Build from the repository root:
#   docker build -f chapters/ch50-infra/Dockerfile -t spoke:v5 .
# --8<-- [start:docker]
FROM python:3.13-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /bin/uv
WORKDIR /src
COPY . .
RUN uv sync --frozen --no-dev --package spoke-infra --no-editable  # (1)

FROM python:3.13-slim
RUN useradd --create-home spoke
COPY --from=build --chown=spoke /src/.venv /app/.venv
USER spoke
ENV PATH=/app/.venv/bin:$PATH SPOKE_PROMPT_VERSION=v5
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=2s CMD python -c \
  "import urllib.request; urllib.request.urlopen('http://localhost:8000/healthz')"
STOPSIGNAL SIGTERM
CMD ["uvicorn", "spoke_infra.app:app", "--host", "0.0.0.0", "--port", "8000", \
     "--timeout-graceful-shutdown", "60"]  # (2) longer than the longest stream
# --8<-- [end:docker]
