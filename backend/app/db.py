from sqlmodel import SQLModel, Session, create_engine
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "smart_mobile_pro.db"
engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})

def init_db():
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
