#!/bin/bash
# Round 9 eval (2026-11-28): serves round 9 as "hl" on GPU1:8011 (the port the Metu generator calls), then judges the
# 401 fixed tests 3 times in geneval4, to compare with round 8 fixed avg 317.7/401 and 246.0/277 Python-comparable. Log ~/hl/eval-r9.log, "R9 EVAL DONE" at the end.
cd /home/ubuntu/hl
exec >> /home/ubuntu/hl/eval-r9.log 2>&1
echo "$(date -u) start vLLM r9 on GPU1:8011"
CUDA_VISIBLE_DEVICES=1 VLLM_USE_DEEP_GEMM=0 VLLM_USE_FLASHINFER_SAMPLER=0 VLLM_USE_FLASHINFER_MOE_FP16=1 \
  setsid nohup venv/bin/vllm serve models/gemma-4-26B-A4B-it --served-model-name base --host 172.18.0.1 --port 8011 \
  --max-model-len 8192 --gpu-memory-utilization 0.85 --enable-lora --max-lora-rank 64 --enable-mixed-moe-lora-format \
  --lora-modules "{\"name\":\"hl\",\"path\":\"out/hl-lora-v9\",\"is_3d_lora_weight\":true}" > vllm-r9-8011.log 2>&1 < /dev/null &
for i in $(seq 1 120); do curl -sf 172.18.0.1:8011/health >/dev/null && break; sleep 5; done
curl -s 172.18.0.1:8011/v1/models | grep -q "hl-lora-v9" || { echo "vLLM r9 NOT UP"; exit 1; }
echo "$(date -u) vLLM r9 up"
cd /home/ubuntu/hl/geneval4
export PATH=/home/ubuntu/hl/venv/bin:$PATH
GEN=/modules/fine-tune-hyperlambda/generator-eval/generate-hyperlambda-gemma.hl
for i in 1 2 3; do
  run=gemma4-r9-fixed-$i
  rm -rf runs/$run
  echo "$(date -u) start $run"
  HLGEN=$GEN python judge.py $run > judge-$run.log 2>&1
  echo "$(date -u) done $run: $(grep "=====" judge-$run.log | tail -1)"
  python3 score277.py $run
done
echo "R9 EVAL DONE"
