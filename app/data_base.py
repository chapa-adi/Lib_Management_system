from sqlmodel import SQLModel, create_engine, Session

DATABASE_URL = "sqlite:///./library.db"  # local SQLite file
engine = create_engine(DATABASE_URL,
                       echo=True,
                       connect_args={"check_same_thread": False})

def init_db():
    """Create all tables"""
    SQLModel.metadata.create_all(engine)

def get_session():
    """Provide a session for FastAPI routes"""
    with Session(engine) as session:
        yield session
