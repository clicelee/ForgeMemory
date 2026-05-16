from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api import health, ingest, query, knowledge
import traceback

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "message": "Internal Server Error",
            "detail": str(exc),
            "traceback": "".join(traceback.format_tb(exc.__traceback__))
        }
    )

@app.on_event("startup")
async def startup_event():
    from app.core.database import SessionLocal, engine, Base
    from app.models import db_models
    from app.services.ai_service import ai_service
    import os

    # 1. Create database tables
    try:
        print("🛠 Creating database tables...")
        Base.metadata.create_all(bind=engine)
    except Exception as db_e:
        print(f"❌ Database connection failed: {db_e}")
        # We don't return here so the app can still start (health check works)
    
    # 2. Seed initial data
    db = SessionLocal()
    try:
        count = db.query(db_models.Knowledge).count()
        if count == 0:
            print("🌱 Seeding initial mock data...")
            mock_files = [
                {"title": "Stamping Press Maintenance", "path": "mock_data/bearing_troubleshooting.txt", "type": "text"},
                {"title": "Common Machinery Issues", "path": "mock_data/common_issues.csv", "type": "file"}
            ]
            
            for file_info in mock_files:
                path = os.path.join("..", file_info["path"])
                if os.path.exists(path):
                    with open(path, "r") as f:
                        content = f.read()
                    
                    try:
                        await ai_service.ingest_data(
                            title=file_info["title"],
                            content=content,
                            source_type=file_info["type"],
                            source_name=os.path.basename(path)
                        )
                    except Exception as ai_e:
                        print(f"⚠️ AI Ingestion failed for {file_info['title']}: {ai_e}")
                    
                    db_entry = db_models.Knowledge(
                        title=file_info["title"],
                        content=content,
                        source_type=file_info["type"],
                        source_name=os.path.basename(path)
                    )
                    db.add(db_entry)
            
            db.commit()
            print("✅ Seeding complete!")
    except Exception as e:
        print(f"❌ Startup process failed: {e}")
    finally:
        db.close()

# Set up CORS
if settings.CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Include routers
app.include_router(health.router, prefix=settings.API_V1_STR, tags=["health"])
app.include_router(ingest.router, prefix=settings.API_V1_STR, tags=["ingest"])
app.include_router(query.router, prefix=settings.API_V1_STR, tags=["query"])
app.include_router(knowledge.router, prefix=settings.API_V1_STR, tags=["knowledge"])

@app.get("/")
async def root():
    return {"message": "Welcome to ForgeMemory API", "docs": "/docs"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
