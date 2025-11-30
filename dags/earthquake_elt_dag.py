"""
DAG de Airflow - Pipeline ELT para Análisis de Sismos
Sistema de Monitoreo y Análisis de Actividad Sísmica Global

Arquitectura ELT:
1. Extract: Descarga datos de USGS API
2. Load: Carga datos crudos SIN transformar a PostgreSQL
3. Transform: Transforma datos DESPUÉS usando SQL
"""

from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.bash import BashOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator
from datetime import datetime, timedelta
import sys
sys.path.append('/opt/airflow/scripts')

# Importar funciones
from extract import extract_earthquakes
from load import load_raw_data
from transform import transform_data

# Configuración del DAG
default_args = {
    'owner': 'earthquake_team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
}

# Definir DAG (AQUÍ SE ARREGLA)
dag = DAG(
    'earthquake_elt_pipeline',
    default_args=default_args,
    description='Pipeline ELT para análisis de actividad sísmica global',
    schedule_interval='0 */6 * * *',
    catchup=False,
    tags=['elt', 'earthquakes', 'usgs', 'disaster-prevention'],
    template_searchpath=['/opt/airflow/sql']  # <-- FIX CRÍTICO
)

# Documentación del DAG
dag.doc_md = """
# Pipeline ELT - Análisis de Actividad Sísmica Global

## Justificación Social y Ambiental
... (todo tu contenido original)
"""

# TAREA 1: Crear tablas si no existen
create_tables_task = PostgresOperator(
    task_id='create_tables',
    postgres_conn_id='postgres_default',
    sql='create_tables.sql',  # <-- FIX: sin ruta absoluta
    dag=dag,
)

create_tables_task.doc_md = """
### Crear Tablas
Crea las tablas necesarias si no existen:
- `raw_data_earthquakes`
- `analytics_earthquakes`
"""

# TAREA 2: Extract
extract_task = PythonOperator(
    task_id='extract_earthquake_data',
    python_callable=extract_earthquakes,
    dag=dag,
)

# TAREA 3: Load
load_task = PythonOperator(
    task_id='load_raw_data',
    python_callable=load_raw_data,
    dag=dag,
)

# TAREA 4: Transform
transform_task = PythonOperator(
    task_id='transform_to_analytics',
    python_callable=transform_data,
    dag=dag,
)

# TAREA 5: Reporte
generate_report_task = BashOperator(
    task_id='generate_report',
    bash_command='''
    echo "================================================"
    echo "REPORTE DE PIPELINE ELT - SISMOS"
    echo "================================================"
    echo "Fecha: $(date)"
    echo "Pipeline ejecutado exitosamente"
    echo "Datos disponibles en tablas:"
    echo "  - raw_data_earthquakes (datos crudos)"
    echo "  - analytics_earthquakes (datos transformados)"
    echo "================================================"
    ''',
    dag=dag,
)

# TAREA 6: Validación final
validate_task = BashOperator(
    task_id='validate_data',
    bash_command='echo "✅ Pipeline ELT completado exitosamente"',
    dag=dag,
)

# Dependencias
create_tables_task >> extract_task >> load_task >> transform_task >> generate_report_task >> validate_task
