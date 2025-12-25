from fastapi import FastAPI
# CORSMiddleware is something that helps our app talk to other websites safely (
from fastapi.middleware.cors import CORSMiddleware  


from app.database import engine, Base
from app.api import auth
# Import snippets module
from app.api import snippet
# from app.models import user
from app.models.user import User
# from app.api import router as api_router
# Line 9: Import snippet models
# from app.models.snippet import Snippet, SnippetVersion, SnippetFile
from app.models.snippet import Snippet, SnippetVersion, SnippetFile, SnippetStar

Base.metadata.create_all(bind=engine)


# making our app(app:brain,title:name of app,description:what it does,version:app version (optional))
app=FastAPI(
    title="Code Snippet Manager",
    description="Collaborative code snippet sharing platform",
    version="1.0.0"
)

# Allowing our app to talk to other websites safely,Anyone can send me requests — I’m open to talk

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all websites to access our app
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)

# Making the first route (homepage),When someone visits site’s homepage( / ),this function runs and sends back this message.
# app.include_router(api_router)

# Include routers
app.include_router(auth.router)
app.include_router(snippet.router)  
#Register snippets router, Making a root route,When someone visits site’s homepage( / ),this function runs and sends back this message.


@app.get("/")
async def root():
    return {"message":"Welcome to Snippet Manager API"}

# Making a health check route,If open /health in browser,it shows { "status": "healthy" }.That means — ✅ your app is running fine.
@app.get("/health")

async def health_check():
    return{"status":"healthy"}



