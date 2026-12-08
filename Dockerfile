# =============================================================================
# C O P Y R I G H T
# -----------------------------------------------------------------------------
# Copyright (c) 2022-2023 by Helmut Konrad Schewe. All rights reserved.
# This file is property of Helmut Konrad Schewe. Any unauthorized copy,
# use or distribution is an offensive act against international law and may
# be prosecuted under federal law. Its content is company confidential.
# =============================================================================

FROM python:3.15.2-slim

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

# System dependencies
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        curl \
    && rm -rf /var/lib/apt/lists/*

# Install application dependencies
COPY pyproject.toml README LICENSE ./

RUN pip install --no-cache-dir ".[production]"

# Copy application source
COPY viewo/ ./viewo

# Install application and remove source files
RUN pip install --no-cache-dir . \
    && rm -rf /app/viewo

# Entrypoint
COPY --chmod=755 env/prod/entrypoint.sh /usr/local/bin/docker-entrypoint.sh

# Persistent and temporary directories
RUN mkdir -p \
    "${SHARED_TODO}" \
    "${SHARED_READY}" \
    "${SHARED_TMP}"

VOLUME ["/data"]

EXPOSE 8080

ENTRYPOINT ["docker-entrypoint.sh"]
