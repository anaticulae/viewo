# =============================================================================
# C O P Y R I G H T
# -----------------------------------------------------------------------------
# Copyright (c) 2022-2023 by Helmut Konrad Schewe. All rights reserved.
# This file is property of Helmut Konrad Schewe. Any unauthorized copy,
# use or distribution is an offensive act against international law and may
# be prosecuted under federal law. Its content is company confidential.
# =============================================================================

FROM python:3.15.2-slim

ENV PYTHONOPTIMIZE=2
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

VOLUME ["/data"]

EXPOSE 8080

RUN apt-get update && apt-get install -y \
    curl \
 && rm -rf /var/lib/apt/lists/*

# Worker
COPY env/prod/entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

WORKDIR /app

COPY pyproject.toml README LICENSE ./
# Install dependencies
RUN pip install .[production]
RUN pip install .
# Copy app
COPY viewo/ ./viewo
RUN pip install . && rm -r /app/viewo

# Application defaults
ENV DEV_SERVER_PORT=8080
ENV DEV_SERVER_URL=0.0.0.0

ENV SHARED_SPACE=/data/shared
ENV SHARED_TODO=/data/shared/todo
ENV SHARED_READY=/data/shared/ready
ENV SHARED_TMP=/data/tmp

RUN mkdir -p \
    ${SHARED_TODO} \
    ${SHARED_READY} \
    ${SHARED_TMP}

ENTRYPOINT ["docker-entrypoint.sh"]
