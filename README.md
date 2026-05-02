# ML/MLOps Task

## What this project does

This is a simple Python pipeline that:

* Reads stock data from a CSV file
* Computes rolling mean on the `close` column
* Generates a signal (1 or 0)
* Outputs metrics and logs

---

## Files in this project

* `run.py` → main code
* `config.yaml` → configuration (seed, window)
* `data.csv` → input data
* `metrics.json` → output metrics
* `run.log` → logs
* `Dockerfile` → for Docker
* `requirements.txt` → dependencies

---

## How to run locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Run:

```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

---

## How to run using Docker

Build:

```bash
docker build -t mlops-task .
```

Run:

```bash
docker run --rm mlops-task
```

---

## Example output

```json
{
  "version": "v1",
  "rows_processed": 9996,
  "metric": "signal_rate",
  "value": 0.49,
  "latency_ms": 56,
  "seed": 42,
  "status": "success"
}
```

---

## Notes

* The program handles errors like missing files or wrong format
* No hardcoded paths are used
* Works both locally and in Docker
