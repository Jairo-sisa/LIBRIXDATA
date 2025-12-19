FROM python:3.11-slim-buster

WORKDIR /python-docker

COPY requirements.txt requirements.txt
RUN pip3 install -r requirements.txt

COPY . .

# 1. CAMBIO CLAVE: Cambiamos el directorio de trabajo FINAL a donde está tu código
WORKDIR /python-docker/my-app

# 2. CAMBIO EN CMD: Como ya estamos dentro de la carpeta 'my-app', 
# en --app ya no ponemos "my-app/run", solo ponemos "run".
# Además, agregamos el puerto 8080 explícitamente para asegurar que coincida con tu docker run.
CMD [ "python", "-m" , "flask", "--app", "run", "run", "--host=0.0.0.0", "--port=8080"]
