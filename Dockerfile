# ---------- base ----------
FROM python:3.13-slim AS base

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*


# ---------- deps-export ----------
FROM base AS deps-export

# uv only lives here
RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock ./

# Generate requirements.txt from lockfile
RUN uv pip compile pyproject.toml \
    -o requirements.txt


# ---------- deps-install ----------
FROM base AS deps-install

COPY --from=deps-export /app/requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt


# ---------- app ----------
FROM base AS app

# copy installed site-packages + binaries
COPY --from=deps-install /usr/local /usr/local

COPY . .

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
