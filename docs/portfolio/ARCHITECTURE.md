# System architecture and research workflow

![System diagram](architecture.svg)

Official data is curated by company and period before Python calculates metrics. The optional local model only reads the selected cards and returns an inference. Test records and downloads are based on reviewed snapshots.

![Research workflow](research-workflow.svg)

The hosted configuration runs the same calculation engine, holds run history in per-session temporary storage and offers a labeled historical AI example. Local mode uses the durable SQLite history and optional loopback model.
