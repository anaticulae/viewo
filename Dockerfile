# =============================================================================
# C O P Y R I G H T
# -----------------------------------------------------------------------------
# Copyright (c) 2022-2023 by Helmut Konrad Schewe. All rights reserved.
# This file is property of Helmut Konrad Schewe. Any unauthorized copy,
# use or distribution is an offensive act against international law and may
# be prosecuted under federal law. Its content is company confidential.
# =============================================================================

FROM python:3.16.0a2-slim

# Python runtime configuration
ENV PYTHONOPTIMIZE=2 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PIP_NO_CACHE_DIR=1

# Application defaults
ENV DEV_SERVER_PORT=8080 \
    DEV_SERVER_URL=0.0.0.0 \
    SHARED_SPACE=/data/shared \
    SHARED_TODO=/data/shared/todo \
    SHARED_READY=/data/shared/ready \
    SHARED_TMP=/data/tmp

WORKDIR /app

# System dependencies and application user
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        curl \
    && rm -rf /var/lib/apt/lists/* \
    && groupadd --system app \
    && useradd --system --gid app --home-dir /app app

# Install production dependencies
COPY pyproject.toml README LICENSE ./
RUN pip install ".[production]"

# Copy and install application
COPY viewo/ ./viewo
RUN pip install . \
    && writers --build \
    && rm -rf /app/viewo

# Entrypoint
COPY --chmod=755 env/prod/entrypoint.sh /usr/local/bin/docker-entrypoint.sh

# Create application directories and assign ownership
RUN mkdir -p \
        "${SHARED_TODO}" \
        "${SHARED_READY}" \
        "${SHARED_TMP}" \
    && chown -R app:app /app /data

# Container configuration
VOLUME ["/data"]

EXPOSE 8080

# Run as non-root
USER app

ENTRYPOINT ["docker-entrypoint.sh"]
