import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()  # lee .env en local (en Render las variables ya vienen del panel)

BASE_DIR = os.path.dirname(os.path.realpath(__file__))

# Si existe DATABASE_URL (Neon/Postgres) se usa esa base; si no, SQLite local como antes.
_url = os.getenv("DATABASE_URL", "").strip()
if _url:
    for prefijo in ("postgres://", "postgresql://"):
        if _url.startswith(prefijo):
            _url = "postgresql+psycopg://" + _url[len(prefijo):]
            break
    DATABASE_URL = _url
else:
    DATABASE_URL = f"sqlite:///{os.path.join(BASE_DIR, 'movies.sqlite')}"

# pool_pre_ping reconecta si Neon suspendió la conexión por inactividad
engine = create_engine(DATABASE_URL, echo=True, pool_pre_ping=True)  # echo=True muestra el SQL
Session = sessionmaker(bind=engine)
Base = declarative_base()