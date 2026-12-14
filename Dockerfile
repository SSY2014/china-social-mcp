# Optional container image (used by directories such as Glama to inspect the server).
FROM python:3.12-slim
RUN useradd --create-home --uid 10001 app
WORKDIR /app
COPY pyproject.toml README.md LICENSE SECURITY.md ./
COPY src ./src
RUN pip install --no-cache-dir . && rm -rf /root/.cache
USER app
ENTRYPOINT ["china-social-mcp"]
