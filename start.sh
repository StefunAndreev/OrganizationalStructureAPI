#!/bin/bash

alembic upgrade head

exec uvicorn main:app --host 0.0.0.0 --port ${WEB_PORT:-8000} --no-server-header
