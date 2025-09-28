from sqlalchemy import Column, Integer, String, DateTime, Boolean, func, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "sqlite:///./db/kmrl_demo.db"

Base = declarative_base()
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, index=True, nullable=False)         # Original filename
    filepath = Column(String, nullable=False)                     # File path
    category = Column(String, index=True)                         # Auto-classified category
    summary = Column(String)                                      # Summarized text
    full_text = Column(String)                                    # Raw extracted text
    dates = Column(String)                                        # Extracted dates (CSV string)
    amounts = Column(String)                                      # Extracted amounts (CSV string)
    invoices = Column(String)                                     # Extracted invoice numbers (CSV string)
    status = Column(String, default="PENDING")                    # PENDING, APPROVED, REJECTED
    routed_to = Column(String)                                    # Department routing
    uploaded_at = Column(DateTime(timezone=True), server_default=func.now())
    approved = Column(Boolean, default=False)                     # Admin approval flag
    uploader_email = Column(String, nullable=True)                # Email of uploader


def init_db():
    """Creates all tables."""
    Base.metadata.create_all(bind=engine)
