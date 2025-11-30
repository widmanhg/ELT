"""
Script de Transformación (T) - ELT Pipeline
Transforma datos DESPUÉS de cargarlos usando SQL
"""
from sqlalchemy import create_engine, text
import os

def transform_data():
    """
    Ejecuta transformaciones SQL DESPUÉS de la carga
    Lee de raw_data_earthquakes y escribe a analytics_earthquakes
    """
    print("=" * 70)
    print("FASE 3: TRANSFORMACIÓN (Transform)")
    print("=" * 70)
    
    # Conexión a PostgreSQL
    conn_string = "postgresql://airflow:airflow@postgres:5432/airflow"
    engine = create_engine(conn_string)
    
    print(f"\n🔄 Ejecutando transformaciones SQL...")
    print(f"   Origen: raw_data_earthquakes (datos crudos)")
    print(f"   Destino: analytics_earthquakes (datos transformados)")
    
    # Leer queries de transformación
    sql_file = '/opt/airflow/sql/transform_queries.sql'
    
    if not os.path.exists(sql_file):
        print(f"❌ No se encontró el archivo: {sql_file}")
        return False
    
    with open(sql_file, 'r') as f:
        transform_query = f.read()
    
    try:
        # Abrir transacción con commit automático
        with engine.begin() as conn:
            # Contar registros en RAW
            raw_count = conn.execute(text("SELECT COUNT(*) FROM raw_data_earthquakes")).scalar()
            print(f"\n📊 Registros en tabla RAW: {raw_count}")
            
            if raw_count == 0:
                print("⚠️  No hay datos en raw_data_earthquakes, nada que transformar")
                return False
            
            # Ejecutar transformación
            print(f"\n⚙️  Ejecutando transformaciones:")
            print(f"   • Limpieza de valores nulos")
            print(f"   • Categorización de magnitud")
            print(f"   • Extracción de país/región")
            print(f"   • Cálculo de características temporales")
            print(f"   • Categorización de profundidad")
            print(f"   • Identificación de riesgo de tsunami")
            
            conn.execute(text(transform_query))
            
            # Contar registros transformados
            analytics_count = conn.execute(text("SELECT COUNT(*) FROM analytics_earthquakes")).scalar()
            print(f"\n✅ Transformación exitosa! Registros transformados: {analytics_count}")
            
            # Estadísticas por categoría de magnitud
            result = conn.execute(text("""
                SELECT 
                    magnitude_category,
                    COUNT(*) as count
                FROM analytics_earthquakes
                GROUP BY magnitude_category
                ORDER BY 
                    CASE magnitude_category
                        WHEN 'Micro' THEN 1
                        WHEN 'Minor' THEN 2
                        WHEN 'Light' THEN 3
                        WHEN 'Moderate' THEN 4
                        WHEN 'Strong' THEN 5
                        WHEN 'Major' THEN 6
                        WHEN 'Great' THEN 7
                    END
            """))
            
            print(f"\n📈 Distribución por categoría:")
            for row in result:
                print(f"   • {row[0]}: {row[1]} sismos")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error en la transformación: {e}")
        return False

if __name__ == "__main__":
    transform_data()
