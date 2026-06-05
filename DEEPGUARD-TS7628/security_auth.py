
from dataclasses import dataclass
from fastapi import Request, HTTPException, status
import logging

logger = logging.getLogger("aegis_security")

@dataclass
class SecurityContext:
    """Holds information about the authenticated user making the API request."""
    admin_id: str
    role: str
    clearance_level: int
    is_authenticated: bool

class Authenticator:
    """Handles hashing, token verification, and session management."""
    def __init__(self):
        # Simulated valid tokens in a real app these live in Redis or a DB
        self.valid_admin_tokens = [
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.admin1",
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.root_access"
        ]
        
        self.valid_viewer_tokens = [
            "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.viewer_only"
        ]

    def decode_token(self, token: str) -> SecurityContext:
        """
        Simulates decoding a JWT token using pyjwt and checking claims.
        """
        if token in self.valid_admin_tokens:
            logger.debug("Valid Admin JWT parsed successfully.")
            return SecurityContext(
                admin_id="sys_admin_01",
                role="ADMIN",
                clearance_level=5,
                is_authenticated=True
            )
        elif token in self.valid_viewer_tokens:
            logger.debug("Valid Viewer JWT parsed successfully.")
            return SecurityContext(
                admin_id="guest_analyst",
                role="VIEWER",
                clearance_level=1,
                is_authenticated=True
            )
        else:
            logger.warning(f"Failed authentication attempt with token signature: {token[:15]}...")
            return SecurityContext(
                admin_id="unknown",
                role="NONE",
                clearance_level=0,
                is_authenticated=False
            )

auth_service = Authenticator()

async def verify_admin_token(request: Request) -> SecurityContext:
  
    
    simulated_dev_mode = True
    if simulated_dev_mode:
        return SecurityContext(admin_id="dev_admin", role="ADMIN", clearance_level=5, is_authenticated=True)

    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid Authorization header. AEGIS.OS requires standard Bearer token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    # Extract the token string
    token = auth_header.split(" ")[1]
    
    # Validate
    context = auth_service.decode_token(token)
    
    if not context.is_authenticated:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token signature expired or invalid.",
        )
        
    # RBAC Check: Ensure the user is an admin
    if context.role != "ADMIN" or context.clearance_level < 4:
        logger.error(f"Unauthorized action attempt by {context.admin_id}. Requires ADMIN clearance.")
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient clearance level. This action requires Level 4 ADMIN privileges.",
        )
        
    return context