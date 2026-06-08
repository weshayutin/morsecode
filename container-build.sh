#!/bin/bash
set -euo pipefail

IMAGE_NAME="morsecode-learner"
IMAGE_TAG="${1:-latest}"
CONTAINER_NAME="morsecode"
DATA_VOLUME="morsecode-data"

if command -v buildah &>/dev/null; then
    echo "==> Building image ${IMAGE_NAME}:${IMAGE_TAG} with buildah"
    buildah bud -t "${IMAGE_NAME}:${IMAGE_TAG}" -f Containerfile .
else
    echo "==> Building image ${IMAGE_NAME}:${IMAGE_TAG} with podman (buildah backend)"
    podman build -t "${IMAGE_NAME}:${IMAGE_TAG}" -f Containerfile .
fi

echo "==> Build complete: ${IMAGE_NAME}:${IMAGE_TAG}"
echo ""
echo "To run the container:"
echo ""
echo "  podman volume create ${DATA_VOLUME}"
echo "  podman run -d --name ${CONTAINER_NAME} \\"
echo "    -p 8080:8080 \\"
echo "    -v ${DATA_VOLUME}:/opt/app-root/data:Z \\"
echo "    -e SECRET_KEY=\$(python3 -c 'import secrets; print(secrets.token_hex(32))') \\"
echo "    ${IMAGE_NAME}:${IMAGE_TAG}"
echo ""
echo "Or use the run helper:"
echo "  ./container-run.sh"
