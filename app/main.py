# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from fastapi.responses import JSONResponse
# from app.config import settings
# from app.api.v1 import auth, users, documents, workflow, collabora, notifications

# # Create FastAPI app
# app = FastAPI(
#     title=settings.PROJECT_NAME,
#     version="1.0.0",
#     description="Document Collaboration System API with 3-level workflow approval",
#     openapi_url=f"{settings.API_V1_STR}/openapi.json"
# )

# # Configure CORS
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=settings.CORS_ORIGINS,
#     allow_credentials=True,
#     allow_methods=["*"],
#     allow_headers=["*"],
# )

# # Health check endpoint
# @app.get("/health")
# def health_check():
#     return {"status": "healthy", "service": "Document Collaboration API"}

# # Include routers
# app.include_router(
#     auth.router,
#     prefix=f"{settings.API_V1_STR}/auth",
#     tags=["Authentication"]
# )

# app.include_router(
#     users.router,
#     prefix=f"{settings.API_V1_STR}/users",
#     tags=["Users"]
# )

# app.include_router(
#     documents.router,
#     prefix=f"{settings.API_V1_STR}/documents",
#     tags=["Documents"]
# )

# app.include_router(
#     workflow.router,
#     prefix=f"{settings.API_V1_STR}/workflow",
#     tags=["Workflow"]
# )

# app.include_router(
#     collabora.router,
#     prefix=f"{settings.API_V1_STR}/collabora",
#     tags=["Collabora Online"]
# )

# app.include_router(
#     notifications.router,
#     prefix=f"{settings.API_V1_STR}/notifications",
#     tags=["Notifications"]
# )

# # Global exception handler
# @app.exception_handler(Exception)
# async def global_exception_handler(request, exc):
#     return JSONResponse(
#         status_code=500,
#         content={
#             "message": "Internal server error",
#             "detail": str(exc)
#         }
#     )

# if __name__ == "__main__":
#     import uvicorn
#     uvicorn.run(
#         "app.main:app",
#         host="0.0.0.0",
#         port=8000,
#         reload=True
#     )


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import settings
from app.api.v1 import auth, users, documents, workflow, collabora, notifications

# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Document Collaboration System API with 3-level workflow approval",
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Configure CORS - CRITICAL FIX
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:8000",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:8000",
        "null"  # Allow file:// protocol for testing
    ],
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods (GET, POST, PUT, DELETE, etc.)
    allow_headers=["*"],  # Allow all headers
    expose_headers=["*"],  # Expose all headers
)

# Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "Document Collaboration API"}

# Include routers
app.include_router(
    auth.router,
    prefix=f"{settings.API_V1_STR}/auth",
    tags=["Authentication"]
)

app.include_router(
    users.router,
    prefix=f"{settings.API_V1_STR}/users",
    tags=["Users"]
)

app.include_router(
    documents.router,
    prefix=f"{settings.API_V1_STR}/documents",
    tags=["Documents"]
)

app.include_router(
    workflow.router,
    prefix=f"{settings.API_V1_STR}/workflow",
    tags=["Workflow"]
)

app.include_router(
    collabora.router,
    prefix=f"{settings.API_V1_STR}/collabora",
    tags=["Collabora Online"]
)

app.include_router(
    notifications.router,
    prefix=f"{settings.API_V1_STR}/notifications",
    tags=["Notifications"]
)

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "message": "Internal server error",
            "detail": str(exc)
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )