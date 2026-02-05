
from flask import Flask, render_template
import pyodbc
import os

app = Flask(__name__)

# Configuración de la base de datos
def get_db_connection():
    try:
        server = os.getenv('DB_SERVER', 'LAPBIOMEDICA\SQLEXPRESS')
        database = os.getenv('DB_NAME', 'HospitalGalenia')
        username = os.getenv('DB_USER', 'flask_project')
        password = os.getenv('DB_PASSWORD', 'labbiomedica')
        driver = os.getenv('DB_DRIVER', '{ODBC Driver 17 for SQL Server}')
        
        conn = pyodbc.connect(
            f'DRIVER={driver};'
            f'SERVER={server};'
            f'DATABASE={database};'
            f'UID={username};'
            f'PWD={password};'
            f'Trusted_Connection=no;'
        )
        return conn
    except Exception as e:
        print(f"Error de conexión: {e}")
        return None

@app.route('/inicio')
def index():
    conn = get_db_connection()
    
    if conn is None:
        return render_template('index.html', 
                             error="No se pudo conectar a la base de datos",
                             equipos=[])
    
    try:
        cursor = conn.cursor()
        
        # Obtener todos los equipos
        cursor.execute("""
            SELECT 
                Codigo_Equipo,
                Nombre_Equipo,
                Categoria,
                Marca,
                Modelo,
                Ubicacion,
                Estado,
                Responsable
            FROM InventarioEquipos
            ORDER BY Codigo_Equipo
        """)
        
        equipos = []
        for row in cursor.fetchall():
            equipos.append({
                'codigo': row.Codigo_Equipo,
                'nombre': row.Nombre_Equipo,
                'categoria': row.Categoria,
                'marca': row.Marca or 'N/A',
                'modelo': row.Modelo or 'N/A',
                'ubicacion': row.Ubicacion,
                'estado': row.Estado,
                'responsable': row.Responsable or 'N/A'
            })
        
        cursor.close()
        conn.close()
        
        return render_template('index.html', error=None, equipos=equipos)
        
    except Exception as e:
        print(f"Error en consulta: {e}")
        return render_template('index.html',
                             error=f"Error al consultar: {str(e)}",
                             equipos=[])

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)