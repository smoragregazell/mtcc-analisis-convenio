import json, math
from dataclasses import dataclass
from typing import Dict, List, Any, Optional
import numpy as np
import pandas as pd
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier

@dataclass
class MTCCConfig:
    historia_meses: int = 18
    soporte_min_abs: int = 50
    soporte_min_pct_convenio: float = 0.03
    prof_arbol: int = 3
    min_hoja: int = 50
    umbral_dpd60_cumplidor_pp: float = -3.0
    umbral_dpd60_alerta_pp: float = 4.0
    umbral_ret_cumplidor_x: float = 0.5
    umbral_ret_alerta_x: float = 2.0
    umbral_baja_cumplidor_x: float = 0.7
    umbral_baja_alerta_x: float = 1.5
    ventana_futuro_retraso_meses: int = 3
    umbral_pago_incompleto_pct: float = 0.95
    publicar_top_k: int = 3

def bucket_edad(a: int) -> str:
    if a < 25: return "<25"
    if a < 35: return "25-34"
    if a < 45: return "35-44"
    if a < 55: return "45-54"
    if a < 65: return "55-64"
    return "65+"

def bucket_antig(m: int) -> str:
    if m < 6: return "<6m"
    if m < 12: return "6-12m"
    if m < 24: return "12-24m"
    if m < 60: return "24-60m"
    return ">60m"

def bucket_cuota(x: float) -> str:
    if pd.isna(x): return "NA"
    if x < 0.15: return "<15%"
    if x < 0.25: return "15-25%"
    if x < 0.35: return "25-35%"
    return ">35%"

def bucket_ingreso(mxn: float) -> str:
    if mxn < 10000: return "<10k"
    if mxn < 20000: return "10-20k"
    if mxn < 35000: return "20-35k"
    if mxn < 60000: return "35-60k"
    return ">60k"

def compute_future_labels(panel: pd.DataFrame, cfg: MTCCConfig) -> pd.DataFrame:
    df = panel.copy()
    if not np.issubdtype(df["mes"].dtype, np.datetime64):
        df["mes"] = pd.to_datetime(df["mes"])
    df = df.sort_values(["convenio_id", "credito_id", "mes"]).reset_index(drop=True)

    # A) DPD60 futuro (T+1..T+H)
    if "dpd60_flag_fut" not in df.columns:
        def _dpd_future(g):
            arr = (g["dias_atraso_max_mes"] >= 60).astype(int).values
            H = cfg.ventana_futuro_retraso_meses
            out = np.zeros(len(arr), dtype=int)
            for i in range(len(arr)):
                jmax = min(len(arr), i + H + 1)
                out[i] = 1 if arr[i+1:jmax].sum() > 0 else 0
            return pd.Series(out, index=g.index)
        df["dpd60_flag_fut"] = df.groupby("credito_id", group_keys=False).apply(_dpd_future)

    # B) Pago incompleto el próximo mes
    if "pago_incompleto_flag_next" not in df.columns:
        def _next_incompleto(g):
            ratio = (g["monto_remesado"].astype(float) / g["monto_retenido"].replace(0, np.nan).astype(float)).fillna(1.0)
            return (ratio < cfg.umbral_pago_incompleto_pct).shift(-1).fillna(0).infer_objects(copy=False).astype(int)
        df["pago_incompleto_flag_next"] = df.groupby("credito_id", group_keys=False).apply(_next_incompleto)

    # C) Baja futura (T+1..T+H)
    if "baja_flag_fut" not in df.columns:
        if "baja_flag" in df.columns:
            def _baja_future(g):
                arr = g["baja_flag"].astype(int).values
                H = cfg.ventana_futuro_retraso_meses
                out = np.zeros(len(arr), dtype=int)
                for i in range(len(arr)):
                    jmax = min(len(arr), i + H + 1)
                    out[i] = 1 if arr[i+1:jmax].sum() > 0 else 0
                return pd.Series(out, index=g.index)
            df["baja_flag_fut"] = df.groupby("credito_id", group_keys=False).apply(_baja_future)
        else:
            df["baja_flag_fut"] = 0
    return df

def base_kpis(df_hist: pd.DataFrame) -> Dict[str, float]:
    if "mes" in df_hist.columns:
        max_m = df_hist["mes"].max()
        min_m = max_m - pd.DateOffset(months=12)
        df12 = df_hist[df_hist["mes"] > min_m].copy()
        if len(df12) >= 100:
            df_hist = df12
    k = {
        "dpd60_rate": round(df_hist["dpd60_flag_fut"].mean() * 100, 2),
        "retencion_parcial_pct": round(df_hist["pago_incompleto_flag_next"].mean() * 100, 2),
        "desafiliacion_mensual_pct": round(df_hist["baja_flag_fut"].mean() * 100, 2),
        "puntualidad_deposito_pct": 88.0,
        "p90_retraso_dias": 17.0,
        "recuperacion_post_baja_pct": 62.0
    }
    return k

def build_buckets(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if "edad_bucket" not in out.columns and "edad" in out.columns:
        out["edad_bucket"] = out["edad"].apply(lambda x: bucket_edad(int(x)))
    if "antig_bucket" not in out.columns and "antig_meses" in out.columns:
        out["antig_bucket"] = out["antig_meses"].apply(lambda x: bucket_antig(int(x)))
    if "cuota_bucket" not in out.columns:
        if "cuota_vs_ingreso" in out.columns:
            out["cuota_bucket"] = out["cuota_vs_ingreso"].apply(bucket_cuota)
        elif {"cuota_mensual","ingreso_mensual"}.issubset(out.columns):
            out["cuota_vs_ingreso"] = (out["cuota_mensual"].astype(float) / out["ingreso_mensual"].replace(0,np.nan).astype(float)).clip(0,1).fillna(0)
            out["cuota_bucket"] = out["cuota_vs_ingreso"].apply(bucket_cuota)
    if "ingreso_bucket" not in out.columns and "ingreso_mensual" in out.columns:
        out["ingreso_bucket"] = out["ingreso_mensual"].apply(lambda x: bucket_ingreso(float(x)))
    if "contacto" in out.columns:
        out["contacto"] = out["contacto"].astype(str).replace({"0":"0/3","1":"1/3","2":"2/3","3":"3/3"})
    return out

def pockets_via_tree(df_hist: pd.DataFrame, base: Dict[str,float], cfg: MTCCConfig) -> List[Dict[str,Any]]:
    bucket_cols = ["edad_bucket","antig_bucket","ingreso_bucket","cuota_bucket",
                   "contrato","puesto","zona","prioridades","contacto","domicilio_verificado"]
    missing = [c for c in bucket_cols if c not in df_hist.columns]
    if missing:
        raise ValueError(f"Faltan columnas para buckets: {missing}")

    enc = OneHotEncoder(sparse_output=False, handle_unknown="ignore")
    X = enc.fit_transform(df_hist[bucket_cols])

    def train_tree(ycol):
        y = df_hist[ycol].values
        tree = DecisionTreeClassifier(max_depth=cfg.prof_arbol, min_samples_leaf=cfg.min_hoja,
                                      class_weight="balanced", random_state=42)
        tree.fit(X, y)
        leaf_id = tree.apply(X)
        return tree, leaf_id

    targets = {
        "DPD60": "dpd60_flag_fut",
        "PAGOS_INCOMPLETOS": "pago_incompleto_flag_next",
        "DESAFILIACION": "baja_flag_fut"
    }

    def kpis_for(idx_mask):
        seg = df_hist.loc[idx_mask]
        n = len(seg)
        return {
            "n": n,
            "dpd60_rate": round(seg["dpd60_flag_fut"].mean()*100, 2),
            "retencion_parcial_pct": round(seg["pago_incompleto_flag_next"].mean()*100, 2),
            "desafiliacion_mensual_pct": round(seg["baja_flag_fut"].mean()*100, 2),
            "puntualidad_deposito_pct": base["puntualidad_deposito_pct"],
            "p90_retraso_dias": base["p90_retraso_dias"]
        }

    pockets = []
    Nconv = df_hist["credito_id"].nunique()

    for eje, ycol in targets.items():
        tree, leaves = train_tree(ycol)
        uniq = np.unique(leaves)
        soporte_min = max(cfg.soporte_min_abs, int(cfg.soporte_min_pct_convenio * Nconv))
        for leaf in uniq:
            idx = np.where(leaves == leaf)[0]
            if len(idx) < soporte_min:
                continue
            sub = df_hist.iloc[idx]
            rule = {c: sub[c].mode().iloc[0] for c in bucket_cols}
            kseg = kpis_for(sub.index)
            lifts = {
                "dpd60_pp": round(kseg["dpd60_rate"] - base["dpd60_rate"], 2),
                "retencion_parcial_pp": round(kseg["retencion_parcial_pct"] - base["retencion_parcial_pct"], 2),
                "desafiliacion_pp": round(kseg["desafiliacion_mensual_pct"] - base["desafiliacion_mensual_pct"], 2),
                "p90_retraso_pp": round(kseg["p90_retraso_dias"] - base["p90_retraso_dias"], 2)
            }
            tipo = None
            if eje == "DPD60":
                if lifts["dpd60_pp"] <= cfg.umbral_dpd60_cumplidor_pp: tipo = "Cumplidor"
                elif lifts["dpd60_pp"] >= cfg.umbral_dpd60_alerta_pp: tipo = "Alerta"
            elif eje == "PAGOS_INCOMPLETOS":
                segv = kseg["retencion_parcial_pct"]; basev = base["retencion_parcial_pct"]
                if basev > 0:
                    if segv <= basev * cfg.umbral_ret_cumplidor_x: tipo = "Cumplidor"
                    elif segv >= basev * cfg.umbral_ret_alerta_x: tipo = "Alerta"
            elif eje == "DESAFILIACION":
                segv = kseg["desafiliacion_mensual_pct"]; basev = base["desafiliacion_mensual_pct"]
                if basev > 0:
                    if segv <= basev * cfg.umbral_baja_cumplidor_x: tipo = "Cumplidor"
                    elif segv >= basev * cfg.umbral_baja_alerta_x: tipo = "Alerta"
            if tipo is None:
                continue
            conf = "Alta" if kseg["n"] >= 100 else ("Media" if kseg["n"] >= 50 else "Baja")
            pockets.append({
                "eje_dominante": eje,
                "tipo": tipo,
                "rule_readable": rule,
                "support_n": int(kseg["n"]),
                "kpis_segmento": {k:v for k,v in kseg.items() if k!="n"},
                "lifts": lifts,
                "confianza": conf
            })

    def impact_score(p):
        if p["eje_dominante"] == "DPD60":
            lift = abs(p["lifts"]["dpd60_pp"])
        elif p["eje_dominante"] == "PAGOS_INCOMPLETOS":
            seg = p["kpis_segmento"]["retencion_parcial_pct"]; basev = base["retencion_parcial_pct"]
            lift = abs(seg/basev - 1.0) * 10 if basev > 0 else 0
        else:
            seg = p["kpis_segmento"]["desafiliacion_mensual_pct"]; basev = base["desafiliacion_mensual_pct"]
            lift = abs(seg/basev - 1.0) * 10 if basev > 0 else 0
        return lift * math.log(1 + p["support_n"])

    cump = [p for p in pockets if p["tipo"]=="Cumplidor"]
    aler = [p for p in pockets if p["tipo"]=="Alerta"]
    cump = sorted(cump, key=impact_score, reverse=True)[:cfg.publicar_top_k]
    aler = sorted(aler, key=impact_score, reverse=True)[:cfg.publicar_top_k]
    return cump + aler

def run_mtcc(panel: pd.DataFrame, cfg: MTCCConfig, mes_publicacion: Optional[str]=None) -> Dict[str, Dict[str,Any]]:
    df0 = panel.copy()
    if not np.issubdtype(df0["mes"].dtype, np.datetime64):
        df0["mes"] = pd.to_datetime(df0["mes"])
    if mes_publicacion is None:
        mes_publicacion = df0["mes"].max().strftime("%Y-%m-%d")
    cutoff = pd.to_datetime(mes_publicacion) - pd.DateOffset(months=cfg.historia_meses)
    df0 = df0[df0["mes"] > cutoff].copy()

    df1 = compute_future_labels(df0, cfg)
    df1 = build_buckets(df1)

    out_by_conv = {}
    for conv, g in df1.groupby("convenio_id"):
        base = base_kpis(g)
        try:
            bolsillos = pockets_via_tree(g, base, cfg)
        except ValueError:
            bolsillos = []
        mtcc = {
            "colectivo_id": conv,
            "mes_publicacion": mes_publicacion,
            "base_kpis": base,
            "bolsillos": bolsillos
        }
        out_by_conv[conv] = mtcc
    return out_by_conv
