# Stage 1: Builder - Install dependencies
FROM python:3.11-slim as builder

# Install uv, the fast package manager
RUN pip install uv

# Set working directory
WORKDIR /app

# Copy dependency definition files first to leverage Docker layer caching
# FIX: Copy README.md here so the build system can find it
COPY pyproject.toml ./
COPY README.md ./

# Install dependencies into a virtual environment
RUN uv venv && uv sync --no-dev

# Copy the application source code
COPY ./src ./src


# Stage 2: Final Image - Create a minimal production image
FROM python:3.11-slim

# Create a non-root user and group for security
RUN groupadd --system --gid 1001 mcpuser && \
    useradd --system --uid 1001 --gid mcpuser mcpuser

# Install curl for the health check and ca-certificates for SSL
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy the virtual environment and source code from the builder stage
COPY --from=builder --chown=mcpuser:mcpuser /app/.venv ./.venv
COPY --from=builder --chown=mcpuser:mcpuser /app/src ./src

# Add the virtual environment's bin directory to the PATH
ENV PATH="/app/.venv/bin:$PATH"

# Set environment variables for Python
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Switch to the non-root user
USER mcpuser

# Expose the port the application runs on (as defined in your .env)
EXPOSE 8050

# A working health check that curls the server's endpoint
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s --retries=3 \
  CMD curl --fail http://localhost:8050/mcp || exit 1

# The command to run the application
CMD ["python", "src/main.py"]