from sqlalchemy import create_engine, Column, Integer, String, Float, ForeignKey, DateTime, Text
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from datetime import datetime
import os

# Connect to the PostgreSQL container defined in docker-compose.yml
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://mbb_admin:secure_dev_password@localhost:5432/saas_analyzer")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class Competitor(Base):
    __tablename__ = 'competitors'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    website_url = Column(String, nullable=False)
    market_gap_hypothesis = Column(Text)
    analyzed_at = Column(DateTime, default=datetime.utcnow)
    
    pricing_tiers = relationship("PricingTier", back_populates="competitor", cascade="all, delete-orphan")

class PricingTier(Base):
    __tablename__ = 'pricing_tiers'
    
    id = Column(Integer, primary_key=True, index=True)
    competitor_id = Column(Integer, ForeignKey('competitors.id'))
    tier_name = Column(String, nullable=False)
    price_usd = Column(Float, nullable=False)
    feature_count = Column(Integer, nullable=False)
    
    competitor = relationship("Competitor", back_populates="pricing_tiers")

# Function to auto-create tables on startup
def init_db():
    Base.metadata.create_all(bind=engine)