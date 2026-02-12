import os
import pandas as pd
from reconstruct_prg import reconstruct_programs
from prepare.normalize import normalize_legible

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_DIR = os.path.join(BASE_DIR, "dataset")

def load_csv(filename):
    csv_path = os.path.join(DATASET_DIR, filename)
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Dataset not found: {csv_path}")
    return pd.read_csv(csv_path)

def load_and_prepare(csv_file: str):
    df = load_csv(csv_file)
    programs, languages = reconstruct_programs(df)
    tokenized_programs = [normalize_legible(p) for p in programs]
    print(f"[+] Programs reconstructed: {len(programs)}")
    return programs, languages, tokenized_programs