"""
FastAPI Server for Smart Media Search
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uvicorn
import logging

from main import SmartMediaSearch

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="Smart Media Search API",
    description="AI-powered media search across multiple stock platforms",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize search system
sms: Optional[SmartMediaSearch] = None


# Pydantic models
class SearchRequest(BaseModel):
    query: str = Field(..., description="Natural language search query")
    content_types: Optional[List[str]] = Field(
        None, 
        description="Filter by content types: video, image, audio"
    )
    max_results: int = Field(20, ge=1, le=100, description="Maximum results")


class SearchResponse(BaseModel):
    query: str
    processed_query: Dict[str, Any]
    results: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    from_cache: bool = False


# Events
@app.on_event("startup")
async def startup_event():
    """Initialize system on startup"""
    global sms
    logger.info("Starting Smart Media Search API...")
    sms = SmartMediaSearch()
    await sms.initialize()
    logger.info("API ready!")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down API...")


# Routes
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "Smart Media Search API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "search": "/api/search",
            "health": "/health",
            "docs": "/docs"
        }
    }


@app.post("/api/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    """
    Search for media across multiple providers
    
    Example queries:
    - "подбери ролики для видео о рыбалке в горах"
    - "найди эпическую музыку в скандинавском стиле"
    - "красивые закаты на океане"
    """
    try:
        result = await sms.search(
            query=request.query,
            content_types=request.content_types,
            max_results=request.max_results
        )
        return result
    except Exception as e:
        logger.error(f"Search error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/search")
async def search_get(
    q: str = Query(..., description="Search query"),
    types: Optional[str] = Query(None, description="Comma-separated content types"),
    limit: int = Query(20, ge=1, le=100, description="Max results")
):
    """
    GET version of search endpoint
    
    Example: /api/search?q=mountain+fishing&types=video,image&limit=10
    """
    content_types = types.split(',') if types else None
    
    try:
        result = await sms.search(
            query=q,
            content_types=content_types,
            max_results=limit
        )
        return result
    except Exception as e:
        logger.error(f"Search error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/suggestions")
async def get_suggestions(
    q: str = Query(..., description="Partial query for suggestions")
):
    """Get query suggestions"""
    try:
        suggestions = await sms.get_suggestions(q)
        return {"query": q, "suggestions": suggestions}
    except Exception as e:
        logger.error(f"Suggestions error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """System health check"""
    try:
        health = await sms.health_check()
        return health
    except Exception as e:
        logger.error(f"Health check error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/cache/clear")
async def clear_cache():
    """Clear cache (admin endpoint)"""
    try:
        await sms.cache.clear()
        return {"status": "success", "message": "Cache cleared"}
    except Exception as e:
        logger.error(f"Cache clear error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/cache/stats")
async def cache_stats():
    """Get cache statistics"""
    try:
        stats = sms.cache.get_stats()
        return stats
    except Exception as e:
        logger.error(f"Cache stats error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )