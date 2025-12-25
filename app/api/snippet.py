# What we're doing: Creating the actual API routes (like adding pages to your website)  
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db
from app.models.user import User
from app.models.snippet import Snippet, SnippetVersion, SnippetFile
from app.schemas.snippet import SnippetCreate, SnippetResponse, SnippetDetailResponse
from app.api.deps import get_current_active_user


router = APIRouter(prefix="/api/v1/snippets", tags=["Snippets"])


@router.post("/", response_model=SnippetDetailResponse, status_code=status.HTTP_201_CREATED)
def create_snippet(
    snippet_data: SnippetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new code snippet"""
    
    # Create snippet
    snippet = Snippet(
        title=snippet_data.title,
        description=snippet_data.description,
        language=snippet_data.language,
        visibility=snippet_data.visibility,
        user_id=current_user.id
    )
    db.add(snippet)
    db.flush()
    
    # Create first version
    version = SnippetVersion(
        snippet_id=snippet.id,
        version_number=1,
        commit_message=snippet_data.commit_message,
        created_by=current_user.id
    )
    db.add(version)
    db.flush()
    
    # Create files
    for file_data in snippet_data.files:
        file = SnippetFile(
            version_id=version.id,
            filename=file_data.filename,
            content=file_data.content,
            language=file_data.language,
            size_bytes=len(file_data.content.encode('utf-8'))
        )
        db.add(file)
    
    db.commit()
    db.refresh(snippet)
    db.refresh(version)
    
    return {
        **snippet.__dict__,
        "files": version.files,
        "current_version": version.version_number
    }


@router.get("/", response_model=List[SnippetResponse])
def list_snippets(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """List all snippets"""
    
    snippets = db.query(Snippet).filter(
        (Snippet.visibility == "public") | (Snippet.user_id == current_user.id)
    ).offset(skip).limit(limit).order_by(Snippet.created_at.desc()).all()
    
    return snippets


@router.get("/{snippet_id}", response_model=SnippetDetailResponse)
def get_snippet(
    snippet_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific snippet"""
    
    snippet = db.query(Snippet).filter(Snippet.id == snippet_id).first()
    
    if not snippet:
        raise HTTPException(status_code=404, detail="Snippet not found")
    
    if snippet.visibility == "private" and snippet.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Increment views
    snippet.views_count += 1
    db.commit()
    
    # Get latest version
    latest_version = db.query(SnippetVersion).filter(
        SnippetVersion.snippet_id == snippet_id
    ).order_by(SnippetVersion.version_number.desc()).first()
    
    return {
        **snippet.__dict__,
        "files": latest_version.files,
        "current_version": latest_version.version_number
    }


@router.delete("/{snippet_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_snippet(
    snippet_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Delete a snippet"""
    
    snippet = db.query(Snippet).filter(Snippet.id == snippet_id).first()
    
    if not snippet:
        raise HTTPException(status_code=404, detail="Snippet not found")
    
    if snippet.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    db.delete(snippet)
    db.commit()


#     @router.post("/") = Create snippet endpoint
# @router.get("/") = List all snippets
# @router.get("/{snippet_id}") = Get one snippet by ID
# @router.delete("/{snippet_id}") = Delete snipp

# @router.post("/{snippet_id}/star")
# def star_snippet(
#     snippet_id: str,
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_active_user)
# ):
#     """Star or unstar a snippet"""
    
#     # Check if snippet exists
#     snippet = db.query(Snippet).filter(Snippet.id == snippet_id).first()
#     if not snippet:
#         raise HTTPException(status_code=404, detail="Snippet not found")
    
#     # Check if already starred
#     existing_star = db.query(SnippetStar).filter(
#         SnippetStar.snippet_id == snippet_id,
#         SnippetStar.user_id == current_user.id
#     ).first()
    
#     if existing_star:
#         # Unstar - remove the star
#         db.delete(existing_star)
#         snippet.stars_count -= 1
#         message = "Unstarred successfully"
#     else:
#         # Star - add a star
#         new_star = SnippetStar(
#             snippet_id=snippet_id,
#             user_id=current_user.id
#         )
#         db.add(new_star)
#         snippet.stars_count += 1
#         message = "Starred successfully"
    
#     db.commit()
    
#     return {
#         "message": message,
#         "stars_count": snippet.stars_count,
#         "is_starred": not existing_star  # True if we just starred it
#     }


# @router.get("/{snippet_id}/stars")
# def get_snippet_stars(
#     snippet_id: str,
#     db: Session = Depends(get_db)
# ):
#     """Get all users who starred this snippet"""
    
#     snippet = db.query(Snippet).filter(Snippet.id == snippet_id).first()
#     if not snippet:
#         raise HTTPException(status_code=404, detail="Snippet not found")
    
#     # Get all stars with user info
#     stars = db.query(SnippetStar).filter(
#         SnippetStar.snippet_id == snippet_id
#     ).all()
    
#     users = []
#     for star in stars:
#         user = db.query(User).filter(User.id == star.user_id).first()
#         users.append({
#             "user_id": user.id,
#             "username": user.username,
#             "starred_at": star.created_at
#         })
    
#     return {
#         "snippet_id": snippet_id,
#         "total_stars": snippet.stars_count,
#         "starred_by": users
#     }


@router.post("/{snippet_id}/star")
def star_snippet(
    snippet_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Star or unstar a snippet"""
    from app.models.snippet import SnippetStar
    
    snippet = db.query(Snippet).filter(Snippet.id == snippet_id).first()
    if not snippet:
        raise HTTPException(status_code=404, detail="Snippet not found")
    
    # Check if already starred
    existing_star = db.query(SnippetStar).filter(
        SnippetStar.snippet_id == snippet_id,
        SnippetStar.user_id == current_user.id
    ).first()
    
    if existing_star:
        # Unstar
        db.delete(existing_star)
        snippet.stars_count -= 1
        message = "Unstarred"
    else:
        # Star
        from app.models.snippet import SnippetStar
        new_star = SnippetStar(
            snippet_id=snippet_id,
            user_id=current_user.id
        )
        db.add(new_star)
        snippet.stars_count += 1
        message = "Starred"
    
    db.commit()
    
    return {"message": message, "stars_count": snippet.stars_count}


@router.get("/{snippet_id}/stars")
def get_snippet_stars(
    snippet_id: str,
    db: Session = Depends(get_db)
):
    """Get list of users who starred this snippet"""
    from app.models.snippet import SnippetStar
    
    snippet = db.query(Snippet).filter(Snippet.id == snippet_id).first()
    if not snippet:
        raise HTTPException(status_code=404, detail="Snippet not found")
    
    stars = db.query(SnippetStar).filter(
        SnippetStar.snippet_id == snippet_id
    ).all()
    
    users = []
    for star in stars:
        user = db.query(User).filter(User.id == star.user_id).first()
        users.append({
            "username": user.username,
            "starred_at": star.created_at
        })
    
    return {
        "total_stars": snippet.stars_count,
        "starred_by": users
    }

@router.post("/{snippet_id}/fork", response_model=SnippetDetailResponse, status_code=status.HTTP_201_CREATED)
def fork_snippet(
    snippet_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Fork a snippet"""
    
    # Get original
    original = db.query(Snippet).filter(Snippet.id == snippet_id).first()
    if not original:
        raise HTTPException(status_code=404, detail="Snippet not found")
    
    if original.user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot fork your own snippet")
    
    if original.visibility == "private":
        raise HTTPException(status_code=403, detail="Cannot fork private snippet")
    
    # Get latest version
    latest_version = db.query(SnippetVersion).filter(
        SnippetVersion.snippet_id == snippet_id
    ).order_by(SnippetVersion.version_number.desc()).first()
    
    # Create fork
    fork = Snippet(
        title=f"{original.title} (fork)",
        description="Forked snippet",
        language=original.language,
        visibility="public",
        user_id=current_user.id,
        parent_snippet_id=original.id
    )
    db.add(fork)
    db.flush()
    
    # Create version
    fork_version = SnippetVersion(
        snippet_id=fork.id,
        version_number=1,
        commit_message="Forked",
        created_by=current_user.id
    )
    db.add(fork_version)
    db.flush()
    
    # Copy files
    for original_file in latest_version.files:
        fork_file = SnippetFile(
            version_id=fork_version.id,
            filename=original_file.filename,
            content=original_file.content,
            language=original_file.language,
            size_bytes=original_file.size_bytes
        )
        db.add(fork_file)
    
    # Update fork count
    original.forks_count += 1
    
    db.commit()
    db.refresh(fork)
    db.refresh(fork_version)
    
    return {
        **fork.__dict__,
        "files": fork_version.files,
        "current_version": fork_version.version_number
    }