FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy

COPY pyproject.toml uv.lock ./
COPY backend/pyproject.toml backend/pyproject.toml
COPY dashboard/pyproject.toml dashboard/pyproject.toml
RUN uv sync --frozen --no-dev --package dashboard

COPY dashboard/ dashboard/

WORKDIR /app/dashboard
EXPOSE 8501
CMD ["uv", "run", "--no-sync", "streamlit", "run", "Toy_Storey.py", "--server.address", "0.0.0.0", "--server.port", "8501"]