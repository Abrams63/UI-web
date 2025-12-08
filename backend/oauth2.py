from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import OAuth2AuthorizationCodeBearer
from pydantic import BaseModel
from typing import Optional
import jwt
from datetime import datetime, timedelta
import secrets
import os
from urllib.parse import urlencode
from backend.auth import SECRET_KEY, ALGORITHM, User, get_current_user

router = APIRouter()

# OAuth2 configuration
CLIENT_ID = os.getenv("OAUTH_CLIENT_ID", "your-client-id")
CLIENT_SECRET = os.getenv("OAUTH_CLIENT_SECRET", "your-client-secret")
REDIRECT_URI = os.getenv("OAUTH_REDIRECT_URI", "http://localhost:8000/auth/callback")
AUTHORIZATION_SERVER = os.getenv("AUTHORIZATION_SERVER", "https://authorization-server.com")

# In-memory storage for authorization codes (use database in production)
authorization_codes = {}

# OAuth2 models
class OAuth2Request(BaseModel):
    client_id: str
    redirect_uri: str
    response_type: str
    scope: Optional[str] = None
    state: Optional[str] = None

class TokenRequest(BaseModel):
    grant_type: str
    code: str
    redirect_uri: str
    client_id: str
    client_secret: str

class OAuth2Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    refresh_token: Optional[str] = None
    scope: Optional[str] = None

# OAuth2 authorization code flow implementation
@router.get("/oauth/authorize")
async def oauth_authorize(
    request: Request,
    client_id: str,
    redirect_uri: str,
    response_type: str,
    scope: Optional[str] = None,
    state: Optional[str] = None
):
    # Verify client_id and redirect_uri
    if client_id != CLIENT_ID:
        raise HTTPException(status_code=400, detail="Invalid client_id")
    
    if redirect_uri != REDIRECT_URI:
        raise HTTPException(status_code=400, detail="Invalid redirect_uri")
    
    if response_type != "code":
        raise HTTPException(status_code=400, detail="Unsupported response_type")
    
    # In a real implementation, you would show an authorization page here
    # For this example, we'll automatically authorize the request
    
    # Generate authorization code
    code = secrets.token_urlsafe(32)
    
    # Store the code with user information
    # In a real implementation, you would associate this with the currently authenticated user
    authorization_codes[code] = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": scope,
        "created_at": datetime.utcnow()
    }
    
    # Redirect back to client with authorization code
    redirect_params = {"code": code}
    if state:
        redirect_params["state"] = state
    
    redirect_url = f"{redirect_uri}?{urlencode(redirect_params)}"
    return {"redirect_url": redirect_url}


@router.post("/oauth/token", response_model=OAuth2Token)
async def oauth_token(token_request: TokenRequest):
    if token_request.grant_type != "authorization_code":
        raise HTTPException(status_code=400, detail="Unsupported grant_type")
    
    if token_request.client_id != CLIENT_ID or token_request.client_secret != CLIENT_SECRET:
        raise HTTPException(status_code=400, detail="Invalid client credentials")
    
    if token_request.redirect_uri != REDIRECT_URI:
        raise HTTPException(status_code=400, detail="Invalid redirect_uri")
    
    # Check if authorization code exists and is valid
    if token_request.code not in authorization_codes:
        raise HTTPException(status_code=400, detail="Invalid authorization code")
    
    code_data = authorization_codes[token_request.code]
    
    # Check if code has expired (codes typically expire after a short time)
    if datetime.utcnow() - code_data["created_at"] > timedelta(minutes=5):
        del authorization_codes[token_request.code]  # Clean up expired code
        raise HTTPException(status_code=400, detail="Authorization code expired")
    
    # Remove the authorization code as they are single-use
    del authorization_codes[token_request.code]
    
    # Create access token
    access_token_expires = timedelta(minutes=30)
    access_token = jwt.encode(
        {
            "sub": "oauth_user",  # In a real implementation, this would be the actual user
            "client_id": token_request.client_id,
            "exp": datetime.utcnow() + access_token_expires,
            "scope": code_data["scope"]
        },
        SECRET_KEY,
        algorithm=ALGORITHM
    )
    
    return OAuth2Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=access_token_expires.seconds
    )


# Example of using OAuth2 protected endpoint
@router.get("/oauth/protected")
async def protected_oauth_endpoint(current_user: User = Depends(get_current_user)):
    return {
        "message": "This is a protected endpoint accessed via OAuth2",
        "user": current_user.username
    }