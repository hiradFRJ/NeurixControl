# Neurix model training

Neurix's model code lives in model/neurix_model. It is initialized from random weights and uses no third-party pretrained model parameters.

Workflow:
1. Prepare and review screenshot/task traces.
2. Store examples as JSONL with instruction, response, and optional image path.
3. Validate with python -m neurix_model.prepare_dataset.
4. Train with python -m neurix_model.train.
5. Run the model endpoint on 127.0.0.1:8100.
6. Configure engine/.env to use the local endpoint.
7. Evaluate on screenshots and tasks not used for training before using computer control.

The first randomly initialized checkpoint is not expected to be capable. Hardware, data quality, dataset size, and held-out evaluation determine actual performance. The included trainer is a baseline, not a production training stack.
