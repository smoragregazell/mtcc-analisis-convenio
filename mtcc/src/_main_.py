import argparse, json, sys
import pandas as pd
import yaml
from .pipeline import MTCCConfig, run_mtcc

def load_cfg(path):
    if not path: return MTCCConfig()
    with open(path, "r") as f:
        y = yaml.safe_load(f)
    return MTCCConfig(**y)

def main():
    ap = argparse.ArgumentParser(description="MTCC: Mapa Trimestral por Convenio")
    ap.add_argument("--input", required=True, help="CSV del panel mensual (crudo)")
    ap.add_argument("--output", required=True, help="Ruta de salida JSON (o carpeta si hay varios convenios)")
    ap.add_argument("--config", help="config YAML (umbrales/ventanas)")
    ap.add_argument("--mes_publicacion", help="YYYY-MM-DD (opcional)")
    args = ap.parse_args()

    df = pd.read_csv(args.input)
    cfg = load_cfg(args.config)
    results = run_mtcc(df, cfg, mes_publicacion=args.mes_publicacion)

    # si output es archivo y hay un solo convenio, escribe ahí; si no, escribe por convenio
    if len(results)==1 and args.output.endswith(".json"):
        conv, mtcc = list(results.items())[0]
        with open(args.output, "w") as f:
            json.dump(mtcc, f, indent=2, ensure_ascii=False)
        print(f"Escrito: {args.output}  (bolsillos={len(mtcc['bolsillos'])})")
    else:
        import os
        os.makedirs(args.output, exist_ok=True)
        for conv, mtcc in results.items():
            path = f"{args.output}/mtcc_{conv}.json"
            with open(path, "w") as f:
                json.dump(mtcc, f, indent=2, ensure_ascii=False)
            print(f"Escrito: {path}  (bolsillos={len(mtcc['bolsillos'])})")

if __name__ == "__main__":
    main()
