"""
Script de Carga (L) - ELT Pipeline
Carga datos crudos SIN TRANSFORMAR a PostgreSQL
"""
import json
import pandas as pd
from sqlalchemy import create_engine
import os

def load_raw_data():
    """
    Carga datos crudos EXACTAMENTE como vienen a la tabla raw_data_earthquakes
    NO se realizan transformaciones en esta etapa (diferencia clave con ETL)
    """
    print("=" * 70)
    print("FASE 2: CARGA (Load)")
    print("=" * 70)
    
    # Conexión a PostgreSQL
    conn_string = "postgresql://airflow:airflow@postgres:5432/airflow"
    engine = create_engine(conn_string)
    
    print(f"\n🔌 Conectando a base de datos PostgreSQL...")
    
    # Leer datos crudos
    raw_file = '/opt/airflow/data/raw/earthquakes_raw_temp.json'
    
    if not os.path.exists(raw_file):
        print(f"❌ No se encontró el archivo: {raw_file}")
        return False
    
    with open(raw_file, 'r') as f:
        earthquakes = json.load(f)
    
    print(f"   Registros a cargar: {len(earthquakes)}")
    
    # Convertir a DataFrame
    df = pd.DataFrame(earthquakes)
    
    # Cargar DATOS CRUDOS sin transformaciones
    print(f"\n📥 Cargando datos CRUDOS a tabla 'raw_data_earthquakes'...")
    print(f"   ⚠️  IMPORTANTE: Datos se cargan EXACTAMENTE como vienen")
    print(f"   ⚠️  NO se realizan transformaciones (arquitectura ELT)")
    
    try:
        # Cargar a PostgreSQL
        df.to_sql(
            'raw_data_earthquakes',
            engine,
            if_exists='append',
            index=False,
            method='multi',
            chunksize=1000
        )
        
        print(f"\n✅ Carga exitosa!")
        print(f"   Tabla: raw_data_earthquakes")
        print(f"   Registros cargados: {len(df)}")
        
        # Verificar carga
        with engine.connect() as conn:
            result = conn.execute("SELECT COUNT(*) FROM raw_data_earthquakes")
            total = result.fetchone()[0]
            print(f"   Total en tabla: {total}")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error en la carga: {e}")
        return False

if __name__ == "__main__":
    load_raw_data()