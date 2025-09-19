# MTCC (Mapa Trimestral de Comportamiento por Convenio)

Pipeline que transforma un **panel mensual crudo** (crédito × mes) en:
- **KPIs base del convenio** y
- hasta **Top 3 “Cumplidores”** y **Top 3 “Alertas”** (subgrupos con reglas simples).

Estos “bolsillos” (subgrupos) son **reglas legibles** (edad/antigüedad/ingreso/contrato/puesto/zona/prioridades/contacto/domicilio/couta%) con **lifts**, **tamaño** y **confianza**, listos para que un LLM los use al evaluar un solicitante.

## Requisitos
`python >= 3.10`
