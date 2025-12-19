
# my-app/run.py
# Declarando nombre de la aplicación e inicializando, crear la aplicación Flask
from app import app

# Importando todos mis Routers (Rutas)
from routers.router_home import *
from routers.router_page_not_found import *
from routers.router_libros import *
from routers.router_prestamos import *
from routers.router_sensores import *
from routers.router_usuarios_nuevo import *
from routers.router_login import *
from routers.router_logs import *
from routers.router_logs_fisicos import *
from routers.router_perfil import *
from routers.router_auth import *
from routers.router_recuperacion import *



# Ejecutando el objeto Flask
if __name__ == '__main__':
    app.debug = True
    app.run()
