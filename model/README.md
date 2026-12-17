# Neurix Native Model

This is NeurixControl's experimental vision-language action model. It starts from random initialization. It does not load OpenAI, GapGPT, Gemini, Claude, Llama, or any other pretrained model weights.

## Initial architecture
- UTF-8 byte tokenizer with 259 token IDs.
- Vision path: 224x224 RGB screenshots, split into 16x16 patches.
- Text/vision transformer: 6 causal transformer blocks, hidden width 256, 8 attention heads.
- Output: next-token prediction, with a structured tool-call convention.
- Weights: random initialization; all learned parameters must come from Neurix training.

The model is a research baseline, not a capable general assistant yet. Source code alone does not make it intelligent; it needs a reviewed dataset, training, validation, and iterative improvement.

## Training data format
One JSON object per line, for example:
{"instruction":"Describe the visible screen and choose the next safe step","response":"<tool_call>{\"name\":\"computer_screenshot\",\"arguments\":{}}</tool_call>","image":"screenshots/example-0001.png"}

The image path is optional and relative to the JSONL file. When absent, the trainer uses a blank image. Keep passwords, private messages, authentication codes, payment data, and personal records out of the dataset. Use only screenshots and traces you have permission to use. Each response should describe the correct next step, not a long unverified sequence.

## Install on Windows
From the repository root:
    cd model
    py -3.11 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    pip install -r requirements.txt

## Validate and train
    python -m neurix_model.prepare_dataset --data data/train.jsonl
    python -m neurix_model.train --data data/train.jsonl --epochs 3 --batch-size 1 --device auto --output checkpoints/neurixcontrol.pt

Training starts from random weights. Small datasets are only useful for experiments and are not expected to yield reliable desktop automation. Keep separate held-out validation and test sets; the initial trainer does not yet implement automatic checkpoint selection.

## Run the native model endpoint
After a trained checkpoint exists:
    uvicorn neurix_model.serve:app --host 127.0.0.1 --port 8100

Health: http://127.0.0.1:8100/health. The endpoint exposes the minimal OpenAI-compatible chat-completions shape required by the local agent, but inference uses the locally stored Neurix checkpoint. It returns HTTP 503 until a checkpoint exists.

## Limitations and next steps
The byte tokenizer is self-contained but inefficient. This small model will struggle with OCR, complex language, long-horizon planning, and unfamiliar interfaces until trained on enough diverse examples. Next work should add validation metrics, mixed precision, gradient accumulation, evaluation benchmarks, a larger learned tokenizer, and carefully reviewed data collection.
