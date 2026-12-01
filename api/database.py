from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import create_engine

import logging

logger = logging.getLogger(__name__)

DATABASE_URL = "sqlite:///./to-do.db"

engine = create_engine(DATABASE_URL, connect_args = {"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        db.rollback()
        logger.error(f"Error de base de datos: {e}")
        raise e
    finally:
        db.close()