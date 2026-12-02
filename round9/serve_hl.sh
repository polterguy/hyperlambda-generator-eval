#!/bin/bash
# Serves base + round 9 as "hl" on GPU 0, port 8012 (2026-11-29: round 9 avg 342.7/401 and 256.7/277 vs round 8 317.7 and 246.0). Round 8 script: serve_hl.sh.bak-r8.
cd /home/ubuntu/hl
export CUDA_VISIBLE_DEVICES=0 VLLM_USE_DEEP_GEMM=0 VLLM_USE_FLASHINFER_SAMPLER=0 VLLM_USE_FLASHINFER_MOE_FP16=1
exec venv/bin/vllm serve models/gemma-4-26B-A4B-it --served-model-name base --host 172.18.0.1 --port 8012 \
  --max-model-len 8192 --gpu-memory-utilization 0.85 --enable-lora --max-lora-rank 64 --enable-mixed-moe-lora-format \
  --lora-modules "{\"name\":\"hl\",\"path\":\"out/hl-lora-v9\",\"is_3d_lora_weight\":true}"
