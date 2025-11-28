"""Authentication middleware for DiaryMCP API."""

from __future__ import annotations

import os
from typing import Optional

from fastapi import HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from starlette.middleware.base import BaseHTTPMiddleware

from shared.utils.logging import get_logger

logger = get_logger(__name__)

# Security scheme for Bearer token
security = HTTPBearer(auto_error=False)


class APIKeyMiddleware(BaseHTTPMiddleware):
    """Middleware to validate API keys for protected endpoints."""

    def __init__(self, app, require_auth: bool = True):
        super().__init__(app)
        self.require_auth = require_auth
        self.api_key = os.environ.get("DIARYMCP_API_KEY")

        if self.require_auth and not self.api_key:
            logger.warning(
                "DIARYMCP_API_KEY not set. API will accept all requests. "
                "Set DIARYMCP_API_KEY environment variable for production."
            )

    async def dispatch(self, request: Request, call_next):
        # Skip auth for health check and docs
        if request.url.path in ["/health", "/docs", "/redoc", "/openapi.json"]:
            return await call_next(request)

        # If auth not required or API key not configured, allow all
        if not self.require_auth or not self.api_key:
            return await call_next(request)

        # Extract token from Authorization header
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            logger.warning("Request without Authorization header: %s %s", request.method, request.url.path)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing Authorization header",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # Parse Bearer token
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            logger.warning("Invalid Authorization header format: %s", auth_header)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid Authorization header format. Expected: Bearer <token>",
                headers={"WWW-Authenticate": "Bearer"},
            )

        token = parts[1]

        # Validate token
        if token != self.api_key:
            logger.warning("Invalid API key attempt from %s", request.client.host if request.client else "unknown")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid API key",
            )

        logger.debug("API key validated for %s %s", request.method, request.url.path)
        return await call_next(request)


def verify_api_key(credentials: Optional[HTTPAuthorizationCredentials] = None) -> bool:
    """Verify API key from credentials.

    Args:
        credentials: HTTP Bearer credentials

    Returns:
        True if valid, raises HTTPException otherwise
    """
    api_key = os.environ.get("DIARYMCP_API_KEY")

    # If no API key configured, allow (for development)
    if not api_key:
        logger.warning("No API key configured - allowing request")
        return True

    if not credentials:
        logger.warning("No credentials provided")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if credentials.credentials != api_key:
        logger.warning("Invalid API key provided")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid API key",
        )

    return True
