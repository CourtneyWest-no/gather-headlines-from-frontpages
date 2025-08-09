from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from typing import List, Tuple
from datetime import datetime
from models import Headline

Base = declarative_base()


class HeadlineDB(Base):
    __tablename__ = 'headlines'
    
    id = Column(Integer, primary_key=True)
    title = Column(Text, nullable=False)
    url = Column(Text, nullable=False)
    href = Column(Text, nullable=False)
    source = Column(String(255), nullable=False)
    first_recorded = Column(DateTime, default=datetime.now)


def create_database(db_path: str = "headlines.db") -> str:
    engine = create_engine(f"sqlite:///{db_path}")
    Base.metadata.create_all(engine)
    return db_path


def get_session(db_path: str = "headlines.db"):
    engine = create_engine(f"sqlite:///{db_path}")
    Session = sessionmaker(bind=engine)
    return Session()


def store_headlines(headlines: List[Headline], db_path: str = "headlines.db") -> Tuple[int, int]:
    """Store headlines, avoiding duplicates. Returns (total_processed, new_stored)."""
    session = get_session(db_path)
    new_stored = 0
    total_processed = len(headlines)
    
    try:
        for headline in headlines:
            # Check if URL already exists
            existing = session.query(HeadlineDB).filter_by(url=headline.url).first()
            if not existing:
                db_headline = HeadlineDB(
                    title=headline.title,
                    url=headline.url,
                    href=headline.href,
                    source=headline.source,
                    first_recorded=headline.first_recorded
                )
                session.add(db_headline)
                new_stored += 1
        
        session.commit()
    except Exception as e:
        session.rollback()
        print(f"Error storing headlines: {e}")
        new_stored = 0
    finally:
        session.close()
    
    return (total_processed, new_stored)


def get_headlines(limit: int = 100, offset: int = 0, db_path: str = "headlines.db") -> List[HeadlineDB]:
    """Get headlines ordered by newest first."""
    session = get_session(db_path)
    try:
        headlines = session.query(HeadlineDB).order_by(HeadlineDB.first_recorded.desc()).limit(limit).offset(offset).all()
        return headlines
    finally:
        session.close()


def get_total_headlines_count(db_path: str = "headlines.db") -> int:
    """Get total number of headlines in database."""
    session = get_session(db_path)
    try:
        count = session.query(HeadlineDB).count()
        return count
    finally:
        session.close()