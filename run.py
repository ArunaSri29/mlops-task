import argparse
import pandas as pd
import yaml
import numpy as np
import json
import logging
import time
import sys
import os

def setup_logging(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

def load_config(config_path):
    if not os.path.exists(config_path):
        raise FileNotFoundError("Config file not found")

    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)

    for key in ["seed", "window", "version"]:
        if key not in config:
            raise ValueError(f"Missing config key: {key}")

    return config

def load_data(input_path):
    if not os.path.exists(input_path):
        raise FileNotFoundError("Input CSV not found")

    df = pd.read_csv(input_path, sep=",", encoding="utf-8", quotechar='"')

    # Remove unwanted quotes inside values
    df = df.apply(lambda x: x.str.strip('"') if x.dtype == "object" else x)

    # Clean column names
    df.columns = df.columns.str.strip().str.lower()


    if df.empty:
        raise ValueError("CSV is empty")

    if "close" not in df.columns:
        raise ValueError(f"Columns found: {list(df.columns)}")

    return df

def process_data(df, window):
    df["rolling_mean"] = df["close"].rolling(window).mean()
    df = df.dropna()
    df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)
    return df

def compute_metrics(df, start_time, config):
    latency = int((time.time() - start_time) * 1000)

    return {
        "version": config["version"],
        "rows_processed": len(df),
        "metric": "signal_rate",
        "value": float(df["signal"].mean()),
        "latency_ms": latency,
        "seed": config["seed"],
        "status": "success"
    }

def write_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=4)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()

    setup_logging(args.log_file)
    start_time = time.time()

    try:
        logging.info("Job started")

        config = load_config(args.config)
        logging.info(f"Config: {config}")

        np.random.seed(config["seed"])

        df = load_data(args.input)
        logging.info(f"Loaded rows: {len(df)}")

        df = process_data(df, config["window"])
        logging.info("Processing done")

        metrics = compute_metrics(df, start_time, config)
        logging.info(f"Metrics: {metrics}")

        write_json(args.output, metrics)

        print(json.dumps(metrics, indent=4))
        logging.info("Job success")

        sys.exit(0)

    except Exception as e:
        error = {
            "version": "v1",
            "status": "error",
            "error_message": str(e)
        }

        write_json(args.output, error)
        logging.error(str(e))

        print(json.dumps(error, indent=4))
        sys.exit(1)

if __name__ == "__main__":
    main()