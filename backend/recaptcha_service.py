import requests
from pydantic import BaseModel
from typing import Optional

class RecaptchaResponse(BaseModel):
    success: bool
    challenge_ts: Optional[str] = None
    hostname: Optional[str] = None
    error_codes: Optional[list] = None

class RecaptchaService:
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
        self.verify_url = "https://www.google.com/recaptcha/api/siteverify"
    
    def verify(self, response_token: str, remote_ip: Optional[str] = None) -> RecaptchaResponse:
        """
        Verify reCAPTCHA response token
        """
        payload = {
            'secret': self.secret_key,
            'response': response_token
        }
        
        if remote_ip:
            payload['remoteip'] = remote_ip
        
        try:
            response = requests.post(self.verify_url, data=payload)
            result = response.json()
            
            return RecaptchaResponse(
                success=result.get('success', False),
                challenge_ts=result.get('challenge_ts'),
                hostname=result.get('hostname'),
                error_codes=result.get('error-codes')
            )
        except Exception as e:
            # In case of network error or invalid response
            return RecaptchaResponse(
                success=False,
                error_codes=[f"Verification failed: {str(e)}"]
            )

# Default instance - in production, configure via environment variables
RECAPTCHA_SECRET_KEY = "6LfZlSETAAAAAOi4lh7GHcSOO0pbXnAMJRhnsr7O"  # This should be changed in production
recaptcha_service = RecaptchaService(secret_key=RECAPTCHA_SECRET_KEY)