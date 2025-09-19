import argparse, json
import pandas as pd
import yaml
from src.mtcc.pipeline import MTCCConfig, run_mtcc

def load_cfg(path):
    if not path: return MTCCConfig()
    with open(path, "r") as f:
        y = yaml.safe_load(f)
    return MTCCConfig(**y)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output_dir", required=True)
    ap.add_argument("--config", default="config/mtcc_config.yaml")
    ap.add_argument("--mes_publicacion")
    args = ap.parse_args()

    df = pd.read_csv(args.input)
    cfg = load_cfg(args.config)
    results = run_mtcc(df, cfg, mes_publicacion=args.mes_publicacion)

    import os
    os.makedirs(args.output_dir, exist_ok=True)
    for conv, mtcc in results.items():
        out = f"{args.output_dir}/mtcc_{conv}.json"
        with open(out, "w") as f:
            json.dump(mtcc, f, indent=2, ensure_ascii=False)
        print(f"Escrito: {out}  (bolsillos={len(mtcc['bolsillos'])})")
