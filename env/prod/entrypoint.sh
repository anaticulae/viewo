#! /usr/bin/bash

export DEV_SERVER_PORT="${DEV_SERVER_PORT:-8080}"
export DEV_SERVER_URL="${DEV_SERVER_URL:-0.0.0.0}"

export SHARED_SPACE="${SHARED_SPACE:-$HOME/.viewo/data/shared}"
export SHARED_TODO="${SHARED_TODO:-$HOME/.viewo/data/todo}"
export SHARED_READY="${SHARED_READY:-$HOME/.viewo/data/ready}"
export SHARED_TMP="${SHARED_TMP:-$HOME/.viewo/data/tmp}"

export VIEWO_HELPDESK="${VIEWO_HELPDESK:-$HOME/.viewo/data/helpdesk}"

export FLASK_DEBUG=0
export FLASK_ENV=production

env | grep -E '^(SHARED_|DEV_SERVER_|VIEWO_|FLASK_)'

echo ""
viewo --version
echo ""
viewo --port=${DEV_SERVER_PORT} --host=${DEV_SERVER_URL}
