import google.generativeai as genai
import os
from dotenv import load_dotenv

# Cargar las variables del archivo .env
load_dotenv()

# Configurar la API Key
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    raise ValueError("No se encontró GOOGLE_API_KEY en el archivo .env")

genai.configure(api_key=api_key)

# Crear el modelo correcto
model = genai.GenerativeModel("gemini-2.5-flash")

# Enviar un mensaje de prueba
prompt = "Hola, ¿puedes confirmarme que estás funcionando correctamente?"
response = model.generate_content(prompt)

# Mostrar respuesta
print("Conexión exitosa con Gemini!")
print("Respuesta del modelo:")
print(response.text)
