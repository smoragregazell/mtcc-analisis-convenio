"""
Generador de datos sintéticos para MTCC
Crea un dataset realista con múltiples convenios, patrones de comportamiento
y suficiente variabilidad para generar bolsillos significativos.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from pathlib import Path

# Configuración de la semilla para reproducibilidad
np.random.seed(42)
random.seed(42)

def generate_synthetic_panel():
    """Genera un panel sintético de datos de créditos"""
    
    # Configuración del dataset
    n_convenios = 5
    n_creditos_por_convenio = 200
    meses_historia = 24  # 2 años de historia
    fecha_inicio = datetime(2023, 1, 1)
    
    # Definir convenios con características diferentes
    convenios = {
        'COBATAB': {
            'tipo': 'gobierno',
            'riesgo_base': 0.15,
            'tamaño_promedio': 12000,
            'perfil_edad': 'adulto_mayor'
        },
        'EMPRESA_X': {
            'tipo': 'privado',
            'riesgo_base': 0.25,
            'tamaño_promedio': 8000,
            'perfil_edad': 'joven'
        },
        'SINDICATO_Y': {
            'tipo': 'sindicato',
            'riesgo_base': 0.20,
            'tamaño_promedio': 15000,
            'perfil_edad': 'adulto'
        },
        'COOPERATIVA_Z': {
            'tipo': 'cooperativa',
            'riesgo_base': 0.18,
            'tamaño_promedio': 10000,
            'perfil_edad': 'adulto'
        },
        'FONDO_W': {
            'tipo': 'fondo',
            'riesgo_base': 0.22,
            'tamaño_promedio': 6000,
            'perfil_edad': 'joven'
        }
    }
    
    all_data = []
    credito_id_counter = 1
    
    for convenio_id, config in convenios.items():
        print(f"Generando datos para {convenio_id}...")
        
        for credito_id in range(1, n_creditos_por_convenio + 1):
            # Generar perfil del crédito
            perfil = generate_credito_profile(config, credito_id)
            
            # Generar historial mensual
            for mes_offset in range(meses_historia):
                fecha_mes = fecha_inicio + timedelta(days=30 * mes_offset)
                
                # Simular evolución del crédito
                evolucion = simulate_credito_evolution(perfil, mes_offset, config)
                
                registro = {
                    'convenio_id': convenio_id,
                    'credito_id': credito_id,
                    'mes': fecha_mes.strftime('%Y-%m-%d'),
                    'edad': perfil['edad'] + (mes_offset // 12),  # Envejecimiento
                    'antig_meses': perfil['antig_meses'] + mes_offset,
                    'ingreso_mensual': perfil['ingreso_mensual'] * (1 + np.random.normal(0, 0.05)),
                    'cuota_mensual': perfil['cuota_mensual'] * (1 + np.random.normal(0, 0.02)),
                    'contrato': perfil['contrato'],
                    'puesto': perfil['puesto'],
                    'zona': perfil['zona'],
                    'prioridades': perfil['prioridades'],
                    'contacto': perfil['contacto'],
                    'domicilio_verificado': perfil['domicilio_verificado'],
                    'dias_atraso_max_mes': evolucion['dias_atraso'],
                    'monto_retenido': perfil['cuota_mensual'] * (1 + np.random.normal(0, 0.01)),
                    'monto_remesado': evolucion['monto_remesado'],
                    'baja_flag': evolucion['baja_flag']
                }
                
                all_data.append(registro)
    
    return pd.DataFrame(all_data)

def generate_credito_profile(config, credito_id):
    """Genera el perfil base de un crédito"""
    
    # Opciones para variables categóricas
    contratos = ['base', 'interino', 'temporal', 'honorarios']
    puestos = ['Operativo', 'Administrativo', 'Supervisor', 'Gerencial', 'Directivo']
    zonas = ['Norte', 'Sur', 'Centro', 'Oriente', 'Poniente']
    prioridades = ['si', 'no']
    contactos = ['0/3', '1/3', '2/3', '3/3']
    domicilios = ['si', 'no']
    
    # Edad basada en el perfil del convenio
    if config['perfil_edad'] == 'joven':
        edad = np.random.randint(22, 35)
    elif config['perfil_edad'] == 'adulto':
        edad = np.random.randint(30, 50)
    else:  # adulto_mayor
        edad = np.random.randint(45, 65)
    
    # Antigüedad (meses)
    antig_meses = np.random.randint(1, 120)
    
    # Ingreso mensual con variabilidad
    ingreso_base = config['tamaño_promedio'] * np.random.uniform(0.7, 1.3)
    ingreso_mensual = max(8000, ingreso_base)
    
    # Cuota mensual (15-35% del ingreso)
    cuota_ratio = np.random.uniform(0.15, 0.35)
    cuota_mensual = ingreso_mensual * cuota_ratio
    
    # Variables categóricas con sesgos según el convenio
    contrato = np.random.choice(contratos, p=[0.6, 0.2, 0.15, 0.05])
    puesto = np.random.choice(puestos, p=[0.4, 0.3, 0.2, 0.08, 0.02])
    zona = np.random.choice(zonas)
    prioridades = np.random.choice(prioridades, p=[0.3, 0.7])
    contacto = np.random.choice(contactos, p=[0.1, 0.2, 0.3, 0.4])
    domicilio_verificado = np.random.choice(domicilios, p=[0.8, 0.2])
    
    return {
        'edad': edad,
        'antig_meses': antig_meses,
        'ingreso_mensual': ingreso_mensual,
        'cuota_mensual': cuota_mensual,
        'contrato': contrato,
        'puesto': puesto,
        'zona': zona,
        'prioridades': prioridades,
        'contacto': contacto,
        'domicilio_verificado': domicilio_verificado
    }

def simulate_credito_evolution(perfil, mes_offset, config):
    """Simula la evolución mensual de un crédito"""
    
    # Probabilidad base de problemas según el convenio
    prob_dpd60 = config['riesgo_base']
    prob_baja = config['riesgo_base'] * 0.1
    
    # Factores de riesgo según características del perfil
    riesgo_edad = 1.2 if perfil['edad'] < 25 or perfil['edad'] > 60 else 1.0
    riesgo_antig = 1.5 if perfil['antig_meses'] < 6 else 1.0
    riesgo_cuota = 1.3 if (perfil['cuota_mensual'] / perfil['ingreso_mensual']) > 0.3 else 1.0
    riesgo_contacto = 1.4 if perfil['contacto'] in ['0/3', '1/3'] else 1.0
    riesgo_domicilio = 1.2 if perfil['domicilio_verificado'] == 'no' else 1.0
    
    # Riesgo combinado
    riesgo_total = prob_dpd60 * riesgo_edad * riesgo_antig * riesgo_cuota * riesgo_contacto * riesgo_domicilio
    
    # Simular DPD60
    if np.random.random() < riesgo_total:
        dias_atraso = np.random.randint(60, 120)
    else:
        dias_atraso = np.random.randint(0, 30)
    
    # Simular pago incompleto
    if dias_atraso > 30:
        monto_remesado = perfil['cuota_mensual'] * np.random.uniform(0.7, 0.95)
    else:
        monto_remesado = perfil['cuota_mensual'] * np.random.uniform(0.95, 1.05)
    
    # Simular baja
    if np.random.random() < prob_baja * riesgo_total:
        baja_flag = 1
    else:
        baja_flag = 0
    
    return {
        'dias_atraso': dias_atraso,
        'monto_remesado': monto_remesado,
        'baja_flag': baja_flag
    }

def main():
    """Función principal para generar y guardar los datos"""
    print("Generando dataset sintético para MTCC...")
    
    # Generar datos
    df = generate_synthetic_panel()
    
    # Guardar en archivo CSV
    output_path = Path("src/data/synthetic_panel_large.csv")
    df.to_csv(output_path, index=False)
    
    print(f"✅ Dataset generado exitosamente!")
    print(f"📊 Filas generadas: {len(df):,}")
    print(f"🏢 Convenios: {df['convenio_id'].nunique()}")
    print(f"💳 Créditos únicos: {df['credito_id'].nunique()}")
    print(f"📅 Rango de fechas: {df['mes'].min()} a {df['mes'].max()}")
    print(f"💾 Guardado en: {output_path}")
    
    # Mostrar estadísticas por convenio
    print("\n📈 Estadísticas por convenio:")
    stats = df.groupby('convenio_id').agg({
        'credito_id': 'nunique',
        'dias_atraso_max_mes': ['mean', 'max'],
        'baja_flag': 'sum'
    }).round(2)
    print(stats)
    
    return df

if __name__ == "__main__":
    df = main()