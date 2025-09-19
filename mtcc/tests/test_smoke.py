import pandas as pd
from src.mtcc.pipeline import MTCCConfig, run_mtcc

def test_run_smoke():
    # panel mini (dos meses, dos créditos); solo prueba que no truene
    df = pd.DataFrame([
        {"convenio_id":"COBATAB","credito_id":1,"mes":"2025-01-01","edad":46,"antig_meses":72,"ingreso_mensual":45000,"cuota_mensual":9000,"contrato":"base","puesto":"Operativo","zona":"Centro","prioridades":"no","contacto":"3/3","domicilio_verificado":"si","dias_atraso_max_mes":0,"monto_retenido":9000,"monto_remesado":9000,"baja_flag":0},
        {"convenio_id":"COBATAB","credito_id":1,"mes":"2025-02-01","edad":46,"antig_meses":73,"ingreso_mensual":45000,"cuota_mensual":9000,"contrato":"base","puesto":"Operativo","zona":"Centro","prioridades":"no","contacto":"3/3","domicilio_verificado":"si","dias_atraso_max_mes":60,"monto_retenido":9000,"monto_remesado":8550,"baja_flag":0},
    ])
    cfg = MTCCConfig(historia_meses=18, min_hoja=50, soporte_min_abs=50)
    out = run_mtcc(df, cfg, mes_publicacion="2025-02-01")
    assert "COBATAB" in out
    assert "base_kpis" in out["COBATAB"]
