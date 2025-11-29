#!/bin/bash
set -e

# echo "=== ULTRALYTICS YOLOv8 + BYTE TRACK === "

# # Suprimir warnings NNPACK do PyTorch
# export USE_NNPACK=0
# export OMP_NUM_THREADS=1
# export PYTORCH_ENABLE_MPS_FALLBACK=1

# if nvidia-smi &> /dev/null; then
#     echo "GPU DETECTADA: $(nvidia-smi --query-gpu=name --format=csv,noheader,nounits | head -1)"
#     export CUDA_VISIBLE_DEVICES=0
#     export YOLO_DEVICE=0
#     export YOLO_HALF=1
# else
#     echo "CPU mode ativado"
#     export YOLO_DEVICE=cpu
# fi

# Modelos (você pode sobrescrever com -e DETECTION_MODEL=...)
export DETECTION_MODEL=${DETECTION_MODEL:-/app/models/yolov8m.pt}
export FACE_MODEL=${FACE_MODEL:-/app/models/yolov8m-face.pt}

echo "Modelo principal: $DETECTION_MODEL"
echo "Modelo face: $FACE_MODEL"

echo "Iniciando API..."
exec "$@"