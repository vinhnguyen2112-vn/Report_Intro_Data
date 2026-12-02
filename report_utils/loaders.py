"""Loader functions for milestone1 data files."""
import json
import pandas as pd

def load_discovery_log(path: str) -> pd.DataFrame:
    """Load discovery_log.json → DataFrame."""
    with open(path) as f:
        data = json.load(f)
    return pd.DataFrame(data)

def load_run_manifest(path: str) -> pd.DataFrame:
    """Load run_manifest.json → DataFrame."""
    with open(path) as f:
        data = json.load(f)
    return pd.DataFrame(data)

def load_resource_samples(path: str) -> pd.DataFrame:
    """Load resource_samples.csv → DataFrame với timestamp parsed."""
    df = pd.read_csv(path, parse_dates=["timestamp"])
    return df

def load_du_report(path: str) -> dict:
    """Parse du_report.txt → dict of key-value pairs."""
    result = {}
    with open(path) as f:
        for line in f:
            if ":" in line and not line.startswith("#"):
                key, val = line.strip().split(":", 1)
                result[key.strip()] = val.strip()
    return result

def load_time_v(path: str) -> dict:
    """Parse time -v output → dict."""
    result = {}
    with open(path) as f:
        for line in f:
            if ":" in line:
                key, val = line.strip().rsplit(":", 1)
                result[key.strip()] = val.strip()
    return result
