# API de películas (FastAPI) + frontend

```
main.py, user_jwt.py, models/, bd/   Backend (FastAPI)
requirements.txt                     Dependencias
frontend/                            Interfaz web (index.html, style.css, app.js, config.js)
reporte/                             Scripts para capturas y PDF
render.yaml                          Despliegue en Render
```

## Local
```
vnv\Scripts\activate            (Windows)   |   source vnv/bin/activate  (Mac/Linux)
pip install -r requirements.txt
copy .env.example .env  y edita sus valores
uvicorn main:app --reload          -> http://127.0.0.1:8000/docs
```
En otra terminal: `cd frontend && python -m http.server 5500` -> http://127.0.0.1:5500

## Variables de entorno
SECRET_KEY, USER_EMAIL, USER_PASSWORD, CORS_ORIGINS (opcional, por defecto *).
`.env` y `vnv/` están en .gitignore.
