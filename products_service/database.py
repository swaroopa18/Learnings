
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

db_url = 'postgresql+psycopg2://postgres:12345678@localhost:5432/fast_api_learning'

engine = create_engine(db_url)

session = sessionmaker(
    autoflush=False,
    autocommit=False,
    bind=engine
)
