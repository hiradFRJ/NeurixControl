# Neurix model training

Neurix's model code lives in model/neurix_model. It is initialized from random weights and uses no third-party pretrained model parameters.

## What training needs
A reviewed dataset of real or deliberately simulated desktop examples with:
- `instruction`: the user's natural-language request and the relevant UI context.
- `response`: the correct next-step answer or one permitted tool call.
- `image`: a screenshot path relative to the JSONL file (strongly recommended for vision tasks).

A useful computer-use model cannot be trained from source code alone. Training requires examples, compute, held-out evaluation, and human review. Generic synthetic text examples cannot teach the model how to interpret arbitrary real desktop screenshots. The repository includes an automatically generated 12-example synthetic UI bootstrap set solely to verify the training pipeline; it is not sufficient for real desktop control.

## Local workflow
Install dependencies, validate data, and train:
```powershell
cd model
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m neurix_model.prepare_dataset --data data/train.jsonl
python -m neurix_model.train --data data/train.jsonl --epochs 3 --batch-size 1 --device auto --output checkpoints/neurixcontrol.pt
```

## GitHub Actions workflow
The **Train Neurix Model** workflow can train a reviewed JSONL dataset already present in the repository. Open Actions → Train Neurix Model → Run workflow, specify the data path and training settings. It uploads a checkpoint artifact. The hosted runner uses CPU and is intended for small experiments, not large-scale pretraining. The automatic bootstrap run uses a smaller 64-hidden, 2-layer model to complete quickly. Its checkpoint is tagged `synthetic-bootstrap` and is deliberately marked not ready for desktop control.

## Integration into Windows app
Place the trained checkpoint at `model/checkpoints/neurixcontrol.pt` before running **Build Windows App**. The build workflow copies it into the installer. If no checkpoint exists, the app still launches but its AI task controls remain disabled.

## Evaluation requirement
The first random checkpoint is not expected to be capable. Validate with held-out screenshots and tasks not used for training. Measure correct screen interpretation, valid action selection, coordinates/action grounding, task completion, and safe refusal before enabling broader computer control.
