from sqlalchemy import Column, Integer, String, JSON, DateTime, func, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class Record(Base):
    __tablename__ = 'records'
    id = Column(String, primary_key=True, index=True)
    project_name = Column(String, nullable=False)
    registry = Column(String, nullable=False)
    vintage = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False)
    extra_metadata = Column(JSON, nullable=True)  # renamed from 'metadata'
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    events = relationship('Event', back_populates='record', cascade='all, delete-orphan')

class Event(Base):
    __tablename__ = 'events'
    id = Column(Integer, primary_key=True, index=True)
    record_id = Column(String, ForeignKey('records.id'), nullable=False)
    event_type = Column(String, nullable=False)
    payload = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    record = relationship('Record', back_populates='events')

class RetireEvent(Base):
    __tablename__ = 'retire_events'
    id = Column(Integer, primary_key=True, index=True)
    record_id = Column(String, ForeignKey('records.id'), nullable=False, unique=True)
    payload = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
