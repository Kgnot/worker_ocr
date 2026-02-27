#!/usr/bin/env bash
# deploy.sh — construye y levanta el worker OCR
# Uso:
#   ./deploy.sh            → 1 réplica
#   ./deploy.sh 5          → 5 réplicas
#   ./deploy.sh 1 --build  → fuerza rebuild de la imagen

set -euo pipefail

REPLICAS=${1:-1}
EXTRA_ARGS=${2:-}

echo "▶ Construyendo imagen..."
docker compose build $EXTRA_ARGS

echo "▶ Levantando $REPLICAS réplica(s) de worker-ocr..."
docker compose up -d --scale worker-ocr="$REPLICAS" --remove-orphans

echo "✔ Worker OCR corriendo con $REPLICAS réplica(s)."
echo "  Logs: docker compose logs -f worker-ocr"

