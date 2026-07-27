from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker

SQLALCHEMY_DATABASE_URL = "sqlite:///./complaints.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class ComplaintDB(Base):
    __tablename__ = "complaints"
    id = Column(Integer, primary_key=True, index=True)
    customer_name = Column(String(100))
    complaint_source = Column(String(100))
    product_name = Column(String(100))
    product_strength = Column(String(100))
    batch_number = Column(String(100))
    manufacturing_date = Column(String(50))
    expiry_date = Column(String(50))
    quantity_affected = Column(String(50))
    complaint_type = Column(String(100))
    complaint_date = Column(String(50))
    severity = Column(String(50))
    priority = Column(String(50))
    original_text = Column(Text)
    # --- BONUS FEATURES ---
    root_cause = Column(Text)
    capa_recommendation = Column(Text)

Base.metadata.create_all(bind=engine)