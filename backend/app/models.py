from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.sql import func
from .database import Base


class AnalysisJob(Base):
    """
    Model for storing analysis job information.
    """
    __tablename__ = "analysis_jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_id = Column(String(50), unique=True, nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    
    # Data dimensions
    original_rows = Column(Integer, nullable=False)
    original_cols = Column(Integer, nullable=False)
    cleaned_rows = Column(Integer, nullable=False)
    cleaned_cols = Column(Integer, nullable=False)
    
    # Stored data and results
    raw_data = Column(JSON, nullable=True)
    cleaned_data = Column(JSON, nullable=True)
    analysis_results = Column(JSON, nullable=True)
    charts = Column(JSON, nullable=True)
    
    # Metadata
    status = Column(String(50), default="processing")
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": self.id,
            "job_id": self.job_id,
            "filename": self.filename,
            "original_rows": self.original_rows,
            "original_cols": self.original_cols,
            "cleaned_rows": self.cleaned_rows,
            "cleaned_cols": self.cleaned_cols,
            "status": self.status,
            "error_message": self.error_message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "raw_data": self.raw_data,
            "cleaned_data": self.cleaned_data,
            "analysis_results": self.analysis_results,
            "charts": self.charts
        }


