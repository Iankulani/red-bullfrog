# =====================
# RED-BULLFROG v1.0.0 - Alpine-based Dockerfile
# =====================
FROM alpine:3.19

LABEL maintainer="Ian Carter Kulani"
LABEL description="RED-BULLFROG Advanced Cybersecurity Tool"
LABEL version="1.0.0"

# Environment
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    TZ=UTC

# Install system dependencies
RUN apk add --no-cache \
    python3 \
    py3-pip \
    bash \
    curl \
    wget \
    git \
    make \
    iputils \
    iproute2 \
    net-tools \
    ca-certificates \
    tzdata \
    sqlite \
    libstdc++ \
    musl-dev \
    gcc \
    python3-dev \
    linux-headers \
    jpeg-dev \
    zlib-dev \
    freetype-dev \
    libpng-dev \
    tk \
    tcl \
    xdotool \
    && rm -rf /var/cache/apk/*

# Create application directory
WORKDIR /app

# Copy requirements first for layer caching
COPY requirements.txt requirements-check.py ./

# Upgrade pip and install Python dependencies
RUN pip3 install --upgrade pip setuptools wheel && \
    pip3 install --no-cache-dir -r requirements.txt

# Copy application source
COPY . .

# Create non-root user
RUN addgroup -S bullfrog && \
    adduser -S bullfrog -G bullfrog && \
    mkdir -p /app/.red_bullfrog /app/red_bullfrog_reports /app/red_bullfrog_temp && \
    chown -R bullfrog:bullfrog /app

# Switch to non-root user
USER bullfrog

# Expose web app port
EXPOSE 5000

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=15s --retries=3 \
    CMD python3 -c "import sys; sys.exit(0)" || exit 1

# Default command
ENTRYPOINT ["python3", "red_bullfrog.py"]
CMD ["--help"]
