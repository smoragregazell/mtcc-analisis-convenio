"""
Analizador de resultados MTCC
Proporciona un resumen claro de los bolsillos generados por convenio.
"""

import json
import pandas as pd
from pathlib import Path
import argparse

def analyze_mtcc_results(output_dir="outputs"):
    """Analiza los resultados de MTCC y genera un resumen"""
    
    output_path = Path(output_dir)
    results_files = list(output_path.glob("mtcc_*.json"))
    
    if not results_files:
        print("❌ No se encontraron archivos de resultados en", output_dir)
        return
    
    print("🔍 ANÁLISIS DE RESULTADOS MTCC")
    print("=" * 50)
    
    all_bolsillos = []
    
    for file_path in results_files:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        convenio = data['colectivo_id']
        base_kpis = data['base_kpis']
        bolsillos = data['bolsillos']
        
        print(f"\n📊 CONVENIO: {convenio}")
        print("-" * 30)
        print(f"📈 KPIs Base:")
        print(f"   • DPD60 Rate: {base_kpis['dpd60_rate']:.1f}%")
        print(f"   • Retención Parcial: {base_kpis['retencion_parcial_pct']:.1f}%")
        print(f"   • Desafiliación: {base_kpis['desafiliacion_mensual_pct']:.1f}%")
        print(f"   • Puntualidad: {base_kpis['puntualidad_deposito_pct']:.1f}%")
        
        print(f"\n🎯 Bolsillos encontrados: {len(bolsillos)}")
        
        cumplidores = [b for b in bolsillos if b['tipo'] == 'Cumplidor']
        alertas = [b for b in bolsillos if b['tipo'] == 'Alerta']
        
        print(f"   ✅ Cumplidores: {len(cumplidores)}")
        print(f"   ⚠️  Alertas: {len(alertas)}")
        
        # Mostrar top cumplidores
        if cumplidores:
            print(f"\n🏆 TOP CUMPLIDORES:")
            for i, bolsillo in enumerate(cumplidores[:3], 1):
                rule = bolsillo['rule_readable']
                lifts = bolsillo['lifts']
                support = bolsillo['support_n']
                confianza = bolsillo['confianza']
                
                print(f"   {i}. {rule['edad_bucket']} años, {rule['puesto']}, {rule['zona']}")
                print(f"      📊 Soporte: {support} | Confianza: {confianza}")
                print(f"      📈 Mejoras: DPD60 {lifts['dpd60_pp']:+.1f}pp, Retención {lifts['retencion_parcial_pp']:+.1f}pp")
                print()
        
        # Mostrar top alertas
        if alertas:
            print(f"🚨 TOP ALERTAS:")
            for i, bolsillo in enumerate(alertas[:3], 1):
                rule = bolsillo['rule_readable']
                lifts = bolsillo['lifts']
                support = bolsillo['support_n']
                confianza = bolsillo['confianza']
                
                print(f"   {i}. {rule['edad_bucket']} años, {rule['puesto']}, {rule['zona']}")
                print(f"      📊 Soporte: {support} | Confianza: {confianza}")
                print(f"      📈 Riesgos: DPD60 {lifts['dpd60_pp']:+.1f}pp, Retención {lifts['retencion_parcial_pp']:+.1f}pp")
                print()
        
        # Agregar a lista general
        for bolsillo in bolsillos:
            bolsillo['convenio'] = convenio
            all_bolsillos.append(bolsillo)
    
    # Resumen general
    print("\n" + "=" * 50)
    print("📋 RESUMEN GENERAL")
    print("=" * 50)
    
    df_bolsillos = pd.DataFrame(all_bolsillos)
    
    if not df_bolsillos.empty:
        print(f"📊 Total de bolsillos generados: {len(df_bolsillos)}")
        print(f"✅ Cumplidores: {len(df_bolsillos[df_bolsillos['tipo'] == 'Cumplidor'])}")
        print(f"⚠️  Alertas: {len(df_bolsillos[df_bolsillos['tipo'] == 'Alerta'])}")
        
        print(f"\n📈 Ejes dominantes:")
        eje_counts = df_bolsillos['eje_dominante'].value_counts()
        for eje, count in eje_counts.items():
            print(f"   • {eje}: {count} bolsillos")
        
        print(f"\n🎯 Confianza de los bolsillos:")
        confianza_counts = df_bolsillos['confianza'].value_counts()
        for conf, count in confianza_counts.items():
            print(f"   • {conf}: {count} bolsillos")
        
        # Top reglas más comunes
        print(f"\n🔍 Patrones más comunes:")
        if 'rule_readable' in df_bolsillos.columns:
            # Analizar patrones en las reglas
            patrones_edad = df_bolsillos['rule_readable'].apply(lambda x: x.get('edad_bucket', '')).value_counts()
            patrones_puesto = df_bolsillos['rule_readable'].apply(lambda x: x.get('puesto', '')).value_counts()
            
            print(f"   📅 Edades más frecuentes:")
            for edad, count in patrones_edad.head(3).items():
                print(f"      • {edad}: {count} bolsillos")
            
            print(f"   💼 Puestos más frecuentes:")
            for puesto, count in patrones_puesto.head(3).items():
                print(f"      • {puesto}: {count} bolsillos")

def main():
    parser = argparse.ArgumentParser(description='Analiza resultados de MTCC')
    parser.add_argument('--output_dir', default='outputs', help='Directorio con los resultados')
    args = parser.parse_args()
    
    analyze_mtcc_results(args.output_dir)

if __name__ == "__main__":
    main()