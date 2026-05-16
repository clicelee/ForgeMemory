from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.core.config import settings
from app.api import health, ingest, query, knowledge
import traceback
import os

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Ensure static/audio exists and mount it
os.makedirs("static/audio", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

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
    
    # 1. Create database tables
    try:
        print("🛠 Creating database tables...")
        Base.metadata.create_all(bind=engine)
    except Exception as db_e:
        print(f"❌ Database connection failed: {db_e}")
    
    # 2. Seed initial data
    db = SessionLocal()
    try:
        count = db.query(db_models.Knowledge).count()
        if count == 0:
            print("🌱 Seeding initial demo scenarios...")
            
            scenarios = [
                {
                    "title": "Press Machine Grinding Noise",
                    "content": "Instructions/Notes:\nIf the machine makes this high-pitched grinding sound, it's usually bearing wear. Don't run it any longer or you'll damage the shaft. First, check bolt 3 on the main housing. If it's loose, the bearing might still be okay. If it's tight, the bearing is shot and needs replacing.\n\nTranscribed Audio:\n(Simulated transcript for grinding noise)",
                    "category": "Maintenance",
                    "source_type": "voice",
                    "source_name": "bearing_wear_high.wav",
                    "audio_path": "static/audio/bearing_wear_high.wav"
                },
                {
                    "title": "Line 4 Press Hydraulic Leak",
                    "content": "Instructions/Notes:\nLine 4 Return Line Leak - Quick Fix\n\nTranscribed Audio:\nHey, this is Bob. I noticed some fluid pooling near the base of the Line 4 press. It wasn't the main hose, just a loose fitting on the return line. If you see this again, don't over-tighten it with a power tool; you'll strip the threads. Just use a standard 14mm wrench and give it a quarter turn. Also, make sure the pressure gauge is showing below 40 PSI before you touch it, or you're gonna get a face full of oil.",
                    "category": "Safety",
                    "source_type": "voice",
                    "source_name": "loose_bolt_knocking.wav", # Using existing wav as placeholder
                    "audio_path": "static/audio/loose_bolt_knocking.wav"
                },
                {
                    "title": "Historical Bearing Troubleshooting",
                    "content": "These are the old legacy notes from 2018 regarding bearing issues. Adding this to the new database.\n(Legacy documentation loaded successfully)",
                    "category": "Maintenance",
                    "source_type": "text",
                    "source_name": "manual_input",
                    "audio_path": None
                }
            ]
            
            for item in scenarios:
                try:
                    # Ingest using local path for Librosa, skips Whisper because text is provided
                    path_to_audio = item["audio_path"] if item["audio_path"] and os.path.exists(item["audio_path"]) else None
                    
                    ai_result = await ai_service.ingest_data(
                        title=item["title"],
                        content=item["content"],
                        category=item["category"],
                        source_type=item["source_type"],
                        source_name=item["source_name"],
                        audio_path=path_to_audio
                    )
                    
                    db_entry = db_models.Knowledge(
                        title=item["title"],
                        content=item["content"],
                        category=item["category"],
                        source_type=item["source_type"],
                        source_name=item["source_name"],
                        structured_data=ai_result.get("structured_data")
                    )
                    db.add(db_entry)
                except Exception as ai_e:
                    print(f"⚠️ AI Ingestion failed for {item['title']}: {ai_e}")
            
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
