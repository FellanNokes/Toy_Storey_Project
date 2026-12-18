FROM python:3.13-slim
COPY --from=ghcr.io/astral-sh/uv:0.8.17 /uv /uvx /bin/

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

COPY pyproject.toml uv.lock ./
COPY dashboard/pyproject.toml dashboard/pyproject.toml
RUN uv sync --frozen --no-dev --package dashboard

COPY dashboard/ dashboard/

# Run as a normal user, not root (--create-home: Streamlit writes to ~/.streamlit)
RUN useradd --create-home appuser
USER appuser

ENV PATH="/app/.venv/bin:$PATH"
WORKDIR /app/dashboard
EXPOSE 8501
CMD ["streamlit", "run", "Toy_Storey.py", "--server.address", "0.0.0.0", "--server.port", "8501", "--server.headless", "true"]
