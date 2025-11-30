"""
Script de Extracción (E) - ELT Pipeline
Descarga datos de sismos de la API de USGS
"""
import requests
import json
import pandas as pd
from datetime import datetime, timedelta
import os

def extract_earthquakes():
    """
    Extrae datos de sismos de la última semana desde la API de USGS
    """
    print("=" * 70)
    print("FASE 1: EXTRACCIÓN (Extract)")
    print("=" * 70)
    
    # Configuración
    url = "https://earthquake.usgs.gov/fdsnws/event/1/query"
    
    # Obtener datos de la última semana
    end_date = datetime.now()
    start_date = end_date - timedelta(days=7)
    
    params = {
        'format': 'geojson',
        'starttime': start_date.strftime('%Y-%m-%d'),
        'endtime': end_date.strftime('%Y-%m-%d'),
        'minmagnitude': 2.5,  # Magnitud mínima
        'orderby': 'time'
    }
    
    print(f"\n📡 Consultando API de USGS...")
    print(f"   Período: {start_date.strftime('%Y-%m-%d')} a {end_date.strftime('%Y-%m-%d')}")
    print(f"   URL: {url}")
    
    try:
        response = requests.get(url, params=params, timeout=30)
        
        if response.status_code == 200:
            data = response.json()
            count = data['metadata']['count']
            
            print(f"\n✅ Extracción exitosa!")
            print(f"   Total de sismos obtenidos: {count}")
            
            # Parsear datos
            earthquakes = []
            for feature in data['features']:
                props = feature['properties']
                coords = feature['geometry']['coordinates']
                
                earthquake = {
                    'id': feature['id'],
                    'magnitude': props.get('mag'),
                    'place': props.get('place'),
                    'time': datetime.fromtimestamp(props['time']/1000) if props.get('time') else None,
                    'updated': datetime.fromtimestamp(props['updated']/1000) if props.get('updated') else None,
                    'timezone': props.get('tz'),
                    'url': props.get('url'),
                    'detail': props.get('detail'),
                    'felt': props.get('felt'),
                    'cdi': props.get('cdi'),
                    'mmi': props.get('mmi'),
                    'alert': props.get('alert'),
                    'status': props.get('status'),
                    'tsunami': props.get('tsunami'),
                    'sig': props.get('sig'),
                    'net': props.get('net'),
                    'code': props.get('code'),
                    'ids': props.get('ids'),
                    'sources': props.get('sources'),
                    'types': props.get('types'),
                    'nst': props.get('nst'),
                    'dmin': props.get('dmin'),
                    'rms': props.get('rms'),
                    'gap': props.get('gap'),
                    'magType': props.get('magType'),
                    'type': props.get('type'),
                    'title': props.get('title'),
                    'longitude': coords[0],
                    'latitude': coords[1],
                    'depth': coords[2]
                }
                
                earthquakes.append(earthquake)
            
            # Guardar datos crudos temporalmente
            output_path = '/opt/airflow/data/raw/earthquakes_raw_temp.json'
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            with open(output_path, 'w') as f:
                json.dump(earthquakes, f, indent=2, default=str)
            
            print(f"\n💾 Datos guardados temporalmente en: {output_path}")
            print(f"   Registros: {len(earthquakes)}")
            
            return earthquakes
            
        else:
            print(f"\n❌ Error en la extracción: {response.status_code}")
            print(f"   Respuesta: {response.text}")
            return None
            
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return None

if __name__ == "__main__":
    extract_earthquakes()