import os
import uuid
import json
import numpy as np
import pandas as pd
from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import traceback

from .database import get_db, init_db
from .models import AnalysisJob
from .services.data_service import DataService
from .services.ai_service import AIService
from .services.chart_service import ChartService
from .services.validation_service import ValidationService

def ensure_json_serializable(data):
    """
    Ensure data is JSON serializable by converting NaN, inf, and other problematic values to None.
    """
    try:
        # First try to serialize to check if it's already valid
        json.dumps(data)
        return data
    except (TypeError, ValueError):
        # If serialization fails, clean the data
        try:
            return DataService._safe_convert_to_list(data)
        except Exception:
            # If that fails too, use the more aggressive cleaning
            return DataService._deep_clean_for_json(data)

# Initialize FastAPI app
app = FastAPI(
    title="AI Data Analyzer",
    description="AI-powered data cleaning and analysis application",
    version="1.0.0"
)

# Configure CORS
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
data_service = DataService()
ai_service = AIService()
chart_service = ChartService()
validation_service = ValidationService()

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup."""
    try:
        init_db()
        print("[SUCCESS] Database initialized successfully")
    except Exception as e:
        print(f"[ERROR] Database initialization error: {str(e)}")


@app.get("/")
async def root():
    """API root endpoint."""
    return {
        "message": "AI Data Analyzer API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "analyze": "/api/analyze",
            "jobs": "/api/jobs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "AI Data Analyzer",
        "version": "1.0.0"
    }


@app.post("/api/analyze")
async def analyze_data(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload and analyze a dataset.
    
    Args:
        file: Uploaded CSV or Excel file
        db: Database session
        
    Returns:
        Analysis job information
    """
    try:
        # Validate file
        if not file.filename:
            raise HTTPException(status_code=400, detail="No file provided")
        
        # Check file extension
        allowed_extensions = ['.csv', '.xlsx', '.xls', '.json', '.tsv', '.txt', '.parquet']
        if not any(file.filename.endswith(ext) for ext in allowed_extensions):
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Check file size (10MB limit)
        file_content = await file.read()
        if len(file_content) > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File size exceeds 10MB limit")
        
        # Generate job ID
        job_id = str(uuid.uuid4())
        
        # Load data
        print(f"[INFO] Loading file: {file.filename}")
        df_raw = data_service.load_file(file_content, file.filename)
        original_shape = df_raw.shape
        
        # Step 1: Validate data structure
        print(f"[INFO] Validating data structure...")
        validation_result = validation_service.validate_data_structure(df_raw)
        
        # Step 2: Correct schema if needed
        if not validation_result["is_structured"]:
            print(f"[FIX] Correcting schema issues...")
            df_corrected, correction_report = validation_service.correct_schema(df_raw, validation_result)
            
            # Generate AI recommendations for further improvements
            ai_recommendations = validation_service.generate_ai_schema_correction(df_corrected, validation_result)
            
            print(f"[SUCCESS] Schema corrections applied: {', '.join(correction_report['corrections_applied'])}")
        else:
            df_corrected = df_raw.copy()
            correction_report = {"corrections_applied": [], "rows_removed": 0, "columns_modified": [], "data_types_converted": []}
            ai_recommendations = {"recommended_actions": [], "confidence_score": 1.0}
        
        # Step 3: Clean data (enhanced cleaning after schema correction)
        print(f"[INFO] Cleaning data...")
        df_clean, cleaning_report = data_service.clean_data(df_corrected.copy())
        
        # Generate data profile
        print(f"[INFO] Generating data profile...")
        data_profile = data_service.generate_data_profile(df_clean)
        
        # Detect outliers
        print(f"[INFO] Detecting outliers...")
        outliers = data_service.detect_outliers(df_clean)
        
        # Calculate correlations
        print(f"[INFO] Calculating correlations...")
        correlation = data_service.calculate_correlation(df_clean)
        
        # Generate AI insights
        print(f"[INFO] Generating AI insights...")
        insights = ai_service.generate_insights(data_profile, cleaning_report)
        
        # Generate charts
        print(f"[INFO] Generating charts...")
        charts = chart_service.generate_all_charts(df_clean, data_profile, outliers, correlation)
        
        # Prepare analysis results
        analysis_results = {
            "data_profile": data_profile,
            "cleaning_report": cleaning_report,
            "validation_result": validation_result,
            "correction_report": correction_report,
            "ai_recommendations": ai_recommendations,
            "outliers": outliers,
            "correlation": correlation,
            "insights": insights
        }
        
        # Store in database - ensure all data is JSON serializable
        job = AnalysisJob(
            job_id=job_id,
            filename=file.filename,
            original_rows=original_shape[0],
            original_cols=original_shape[1],
            cleaned_rows=df_clean.shape[0],
            cleaned_cols=df_clean.shape[1],
            raw_data=ensure_json_serializable(data_service.dataframe_to_json(df_raw, max_rows=100)),
            cleaned_data=ensure_json_serializable(data_service.dataframe_to_json(df_clean, max_rows=100)),
            analysis_results=ensure_json_serializable(analysis_results),
            charts=ensure_json_serializable(charts),
            status="completed"
        )
        
        try:
            db.add(job)
            db.commit()
            db.refresh(job)
        except Exception as e:
            db.rollback()
            print(f"[ERROR] Database error: {str(e)}")
            # If it's a JSON serialization error, try to clean the data more aggressively
            if "invalid input syntax for type json" in str(e).lower() or "nan" in str(e).lower():
                print("[FIX] Attempting to fix JSON serialization issues...")
                # Create a more aggressively cleaned version using deep cleaning
                job.raw_data = DataService._deep_clean_for_json(data_service.dataframe_to_json(df_raw, max_rows=50))
                job.cleaned_data = DataService._deep_clean_for_json(data_service.dataframe_to_json(df_clean, max_rows=50))
                job.analysis_results = DataService._deep_clean_for_json(analysis_results)
                job.charts = DataService._deep_clean_for_json(charts)
                
                try:
                    db.add(job)
                    db.commit()
                    db.refresh(job)
                    print("[SUCCESS] Successfully saved with cleaned data")
                except Exception as e2:
                    db.rollback()
                    print(f"[ERROR] Still failed after cleaning: {str(e2)}")
                    raise HTTPException(status_code=500, detail=f"Data serialization error: {str(e2)}")
            else:
                raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")
        
        print(f"[SUCCESS] Analysis completed: {job_id}")
        
        return {
            "job_id": job_id,
            "filename": file.filename,
            "status": "completed",
            "message": "Analysis completed successfully",
            "results": job.to_dict()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        error_msg = str(e)
        print(f"[ERROR] Analysis error: {error_msg}")
        print(traceback.format_exc())
        
        # Try to save error to database
        try:
            job = AnalysisJob(
                job_id=str(uuid.uuid4()),
                filename=file.filename if file.filename else "unknown",
                original_rows=0,
                original_cols=0,
                cleaned_rows=0,
                cleaned_cols=0,
                status="failed",
                error_message=error_msg
            )
            db.add(job)
            db.commit()
        except:
            pass
        
        raise HTTPException(status_code=500, detail=f"Analysis failed: {error_msg}")


@app.get("/api/jobs")
async def list_jobs(
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
):
    """
    List all analysis jobs.
    
    Args:
        limit: Maximum number of jobs to return
        offset: Number of jobs to skip
        db: Database session
        
    Returns:
        List of jobs
    """
    try:
        jobs = db.query(AnalysisJob)\
            .order_by(AnalysisJob.created_at.desc())\
            .limit(limit)\
            .offset(offset)\
            .all()
        
        total = db.query(AnalysisJob).count()
        
        return {
            "total": total,
            "limit": limit,
            "offset": offset,
            "jobs": [
                {
                    "job_id": job.job_id,
                    "filename": job.filename,
                    "status": job.status,
                    "original_rows": job.original_rows,
                    "original_cols": job.original_cols,
                    "cleaned_rows": job.cleaned_rows,
                    "cleaned_cols": job.cleaned_cols,
                    "created_at": job.created_at.isoformat() if job.created_at else None
                }
                for job in jobs
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch jobs: {str(e)}")


@app.get("/api/jobs/{job_id}")
async def get_job(job_id: str, db: Session = Depends(get_db)):
    """
    Get analysis results for a specific job.
    
    Args:
        job_id: Job ID
        db: Database session
        
    Returns:
        Job details with full results
    """
    try:
        job = db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).first()
        
        if not job:
            raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
        
        return job.to_dict()
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch job: {str(e)}")


@app.get("/api/jobs/{job_id}/validation")
async def get_job_validation(job_id: str, db: Session = Depends(get_db)):
    """
    Get validation and correction details for a specific job.
    
    Args:
        job_id: Job ID
        db: Database session
        
    Returns:
        Validation and correction information
    """
    try:
        job = db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).first()
        
        if not job:
            raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
        
        if not job.analysis_results:
            raise HTTPException(status_code=404, detail="Analysis results not available")
        
        # Extract validation and correction information
        validation_info = {
            "job_id": job.job_id,
            "filename": job.filename,
            "validation_result": job.analysis_results.get("validation_result", {}),
            "correction_report": job.analysis_results.get("correction_report", {}),
            "ai_recommendations": job.analysis_results.get("ai_recommendations", {}),
            "data_quality_score": job.analysis_results.get("validation_result", {}).get("data_quality_score", 100)
        }
        
        return validation_info
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch validation info: {str(e)}")


@app.delete("/api/jobs/{job_id}")
async def delete_job(job_id: str, db: Session = Depends(get_db)):
    """
    Delete an analysis job.
    
    Args:
        job_id: Job ID
        db: Database session
        
    Returns:
        Success message
    """
    try:
        job = db.query(AnalysisJob).filter(AnalysisJob.job_id == job_id).first()
        
        if not job:
            raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
        
        db.delete(job)
        db.commit()
        
        return {
            "message": f"Job {job_id} deleted successfully",
            "job_id": job_id
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete job: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8000))
    debug = os.getenv("DEBUG", "True").lower() == "true"
    
    uvicorn.run(
        "app.main:app",
        host=host,
        port=port,
        reload=debug
    )
