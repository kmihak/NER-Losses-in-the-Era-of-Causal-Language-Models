# Experiment records

No model experiments have been run. `experiment-log.jsonl` is deliberately empty; dataset acquisition/audit evidence is under `data/manifests/`.

Append real experiment events as JSON Lines when training begins. Recommended event fields are `run_id`, `timestamp_utc`, `event` (planned/started/completed/failed), `config_path`, `config_sha256`, `code_revision`, `dataset_manifest_sha256`, `seed`, and `artifact_path`. A planned event contains no measured scores.

Store each run's resolved configuration, code state, environment, command, data/model revisions, predictions, metrics, and checkpoint hashes in `runs/<run-id>/`. Keep those local by default. Record retries under new IDs and preserve failures. Publish only reviewed summaries under `summaries/`; manuscript tables and PDF figures must be derived from the corresponding recorded runs.
