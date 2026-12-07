# CSC336 Assignment 3 — Multistage Dockerfile for the Notes web app.
# Stage 1 (build): install all Python dependencies into /install.
# Stage 2 (runtime): a slim image that copies only the installed
# dependencies and the application code from the build stage, so the
# final image stays small and contains no build tools.

# ---------- Stage 1 - Build stage ----------
FROM python:3.12-slim AS builder
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt
COPY . .

# ---------- Stage 2 - Runtime stage ----------
FROM python:3.12-slim
WORKDIR /app
COPY --from=builder /install /usr/local
COPY --from=builder /app/application.py .
COPY --from=builder /app/templates ./templates
EXPOSE 5000
CMD ["python", "application.py"]
