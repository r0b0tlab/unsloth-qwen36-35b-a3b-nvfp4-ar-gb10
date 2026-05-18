# Unsloth Qwen3.6-35B-A3B NVFP4 AR benchmark on NVIDIA GB10

Public, sanitized benchmark results for `unsloth/Qwen3.6-35B-A3B-NVFP4` running pure autoregressive decoding on a single NVIDIA GB10 system with vLLM.

Credit: @mr-r0b0t on X — r0b0tlab

## Headline result

- Model: `unsloth/Qwen3.6-35B-A3B-NVFP4`
- Hardware: NVIDIA GB10, single GPU
- Runtime: vLLM 0.20.1
- Mode: autoregressive only
- Speculative decoding: disabled
- MTP/self-drafting: disabled
- NVFP4 backend: Marlin
- Best synthetic row: concurrency 32
- Output throughput: 334.16 tok/s
- Total token throughput: 1703.08 tok/s
- Request throughput: 2.61 req/s

## Serving configuration

```json
{
  "max_model_len": 4096,
  "max_num_batched_tokens": 24576,
  "max_num_seqs": 256,
  "gpu_memory_utilization": 0.92,
  "dtype": "bfloat16",
  "attention_backend": "flash_attn",
  "nvfp4_backend": "Marlin",
  "generation_config": "vllm",
  "default_chat_template_kwargs": {
    "enable_thinking": false
  }
}
```

## Synthetic AR ramp

`vllm bench serve`, random dataset, 512 input tokens, 128 output tokens, 64 prompts per row, request rate `inf`, greedy sampling, ignore EOS.

| Concurrency | Completed requests | Output tok/s | Total tok/s | Mean TTFT ms | Mean TPOT ms |
|---:|---:|---:|---:|---:|---:|
| 1 | 64 | 45.36 | 231.21 | 163.20 | 20.93 |
| 4 | 64 | 137.73 | 701.95 | 378.39 | 26.29 |
| 8 | 64 | 206.14 | 1050.64 | 638.82 | 34.07 |
| 16 | 64 | 293.59 | 1496.31 | 1226.33 | 45.25 |
| 32 | 64 | 334.16 | 1703.08 | 4845.10 | 58.27 |

## Task benchmark rows

AR-only benchmark client rows for GSM8K, MATH500, and HumanEval with 16 prompts per row and max new tokens 128.

| Dataset | Concurrency | Prompts | Max new tokens | Latency s | Output tokens | Throughput tok/s | Status |
|---|---:|---:|---:|---:|---:|---:|---|
| gsm8k | 1 | 16 | 128 | 44.5 | 2048 | 45.99 | ok |
| gsm8k | 4 | 16 | 128 | 14.2 | 2048 | 144.22 | ok |
| gsm8k | 8 | 16 | 128 | 9.1 | 2048 | 224.17 | ok |
| math500 | 1 | 16 | 128 | 44.3 | 2048 | 46.27 | ok |
| math500 | 4 | 16 | 128 | 14.4 | 2048 | 142.50 | ok |
| math500 | 8 | 16 | 128 | 9.4 | 2048 | 218.05 | ok |
| humaneval | 1 | 16 | 128 | 40.4 | 1871 | 46.31 | ok |
| humaneval | 4 | 16 | 128 | 14.0 | 1897 | 135.92 | ok |
| humaneval | 8 | 16 | 128 | 9.5 | 1852 | 195.61 | ok |

## Validation

The source run passed these gates before publication:

- Tokenizer and processor loaded successfully.
- Served model identity matched the API model list.
- Smoke request returned non-empty content.
- Server log confirmed `MarlinNvFp4LinearKernel` for NVFP4 GEMM.
- Server log confirmed `'MARLIN'` NvFp4 MoE backend.
- All synthetic and task benchmark rows completed successfully.

Minimal sanitized backend evidence is in `evidence/marlin_backend_evidence.txt`.

## Reproducibility

Install a vLLM environment compatible with Qwen3.6 and the GB10 stack, then set:

```bash
export MODEL_DIR=/path/to/unsloth/Qwen3.6-35B-A3B-NVFP4
export MODEL_NAME=unsloth-qwen36-35b-a3b-nvfp4-ar
export VLLM_USE_FLASHINFER_MOE_FP4=0
export VLLM_NVFP4_GEMM_BACKEND=marlin
export VLLM_TEST_FORCE_FP8_MARLIN=1
export VLLM_MARLIN_USE_ATOMIC_ADD=1
```

Serve AR-only:

```bash
vllm serve "$MODEL_DIR"   --served-model-name "$MODEL_NAME"   --host 127.0.0.1 --port 8000   --tensor-parallel-size 1   --dtype bfloat16   --max-model-len 4096   --attention-backend flash_attn   --reasoning-parser qwen3   --default-chat-template-kwargs '{"enable_thinking":false}'   --mm-encoder-tp-mode data   --generation-config vllm   --gpu-memory-utilization 0.92   --max-num-batched-tokens 24576   --max-num-seqs 256   --trust-remote-code
```

Run the synthetic ramp:

```bash
for C in 1 4 8 16 32; do
  vllm bench serve     --backend openai-chat     --host 127.0.0.1 --port 8000     --endpoint /v1/chat/completions     --model "$MODEL_NAME"     --tokenizer "$MODEL_DIR"     --trust-remote-code     --dataset-name random     --random-input-len 512     --random-output-len 128     --random-range-ratio 0.0     --num-prompts 64     --max-concurrency "$C"     --request-rate inf     --ignore-eos     --temperature 0.0     --save-result
 done
```

For task rows, use a benchmark client that sends OpenAI-compatible requests to the same served model with this matrix:

- Datasets: `gsm8k`, `math500`, `humaneval`
- Concurrency: `1`, `4`, `8`
- Prompts per row: `16`
- Max new tokens: `128`
- Temperature: `0.0`
- Top-p: `1.0`
- Top-k: `1`

## Published files

- `results/synthetic_ar_ramp.csv`: sanitized synthetic throughput and latency rows.
- `results/task_benchmarks.csv`: sanitized task benchmark rows.
- `results/config.json`: public-safe serving and benchmark matrix configuration.
- `evidence/marlin_backend_evidence.txt`: minimal sanitized backend evidence.
- `scripts/render_tables.py`: helper to print summary rows from the CSV files.
- `scripts/check_public_safety.py`: local PII/secret scan used before publication.

## Privacy and sanitization

This repository intentionally excludes raw operational logs, local run directories, process snapshots, email delivery records, private hostnames, LAN IPs, and local filesystem paths. Metrics were extracted from the source run and rewritten into public-safe CSV/JSON files.

## License

MIT
