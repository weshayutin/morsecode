#!/bin/bash
set -euo pipefail

IMAGE_NAME="morsecode-learner"
IMAGE_TAG="${1:-latest}"
CONTAINER_NAME="morsecode"
DATA_VOLUME="morsecode-data"
PORT="${PORT:-8080}"

podman volume inspect "${DATA_VOLUME}" &>/dev/null || podman volume create "${DATA_VOLUME}"

if podman container exists "${CONTAINER_NAME}" 2>/dev/null; then
    echo "==> Stopping existing container '${CONTAINER_NAME}'"
    podman stop "${CONTAINER_NAME}" 2>/dev/null || true
    podman rm "${CONTAINER_NAME}" 2>/dev/null || true
fi

SECRET_KEY="${SECRET_KEY:-$(python3 -c 'import secrets; print(secrets.token_hex(32))')}"

echo "==> Starting ${CONTAINER_NAME} on port ${PORT}"
podman run -d \
    --name "${CONTAINER_NAME}" \
    -p "${PORT}:8080" \
    -v "${DATA_VOLUME}:/opt/app-root/data:Z" \
    -e SECRET_KEY="${SECRET_KEY}" \
    "${IMAGE_NAME}:${IMAGE_TAG}"

echo "==> Container running: http://localhost:${PORT}"
echo "    Logs: podman logs -f ${CONTAINER_NAME}"
echo "    Stop: podman stop ${CONTAINER_NAME}"
