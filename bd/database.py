import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

BASE_DIR = os.path.dirname(os.path.realpath(__file__))
DATABASE_URL = "postgresql://neondb_owner:npg_V0zIsBlvn1oG@ep-round-rice-bd9k32kd-pooler.c-8.us-east-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require"

engine = create_engine(DATABASE_URL, echo=True)  # echo=True muestra el SQL en consola
Session = sessionmaker(bind=engine)
Base = declarative_base()