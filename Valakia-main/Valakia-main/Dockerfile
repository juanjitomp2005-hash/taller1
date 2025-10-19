# Imagen base
FROM python:3.11-slim

# Evita que Python genere archivos .pyc
ENV PYTHONDONTWRITEBYTECODE=1
# Evita que el output se guarde en buffer
ENV PYTHONUNBUFFERED=1

# Establece el directorio de trabajo dentro del contenedor
WORKDIR /app

# Instala dependencias del sistema necesarias para psycopg2 y Django
RUN apt-get update && apt-get install -y \
    libpq-dev gcc \
    && pip install --upgrade pip

# Copia los archivos del proyecto al contenedor
COPY . /app/

# Instala las dependencias de Python
RUN pip install -r requirements.txt

# Expone el puerto del servidor Django
EXPOSE 8000

# Comando por defecto al iniciar el contenedor
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
