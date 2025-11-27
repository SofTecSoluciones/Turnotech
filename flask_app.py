"""
Archivo para Flask-Migrate (necesario para comandos 'flask db')
"""
from app import create_app

app = create_app()

if __name__ == '__main__':
    app.run()

