# Secure FastAPI Backend with JWT, RBAC, and Monitoring

This is a comprehensive backend implementation using FastAPI that includes authentication, authorization, and monitoring capabilities.

## Features

1. **JWT Authentication**: Secure token-based authentication system
2. **Role-Based Access Control (RBAC)**: User roles with different permission levels
3. **OAuth2 Flow**: Implementation of OAuth2 authorization code flow
4. **Email Service**: Migrated from PHP mailer functionality
5. **Search Service**: Full-text search capability
6. **reCAPTCHA Integration**: Spam protection
7. **System Monitoring**: Comprehensive monitoring with health checks and metrics

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables:
```bash
export SECRET_KEY="your-super-secret-key-change-in-production"
export OAUTH_CLIENT_ID="your-oauth-client-id"
export OAUTH_CLIENT_SECRET="your-oauth-client-secret"
export OAUTH_REDIRECT_URI="http://localhost:8000/auth/callback"
```

## Usage

1. Start the server:
```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

2. Access the API at `http://localhost:8000`

## API Endpoints

### Authentication
- `POST /register` - User registration
- `POST /login` - User login
- `GET /users/me` - Get current user info

### OAuth2
- `GET /oauth/authorize` - OAuth2 authorization endpoint
- `POST /oauth/token` - OAuth2 token endpoint
- `GET /oauth/protected` - OAuth2 protected endpoint

### Protected Endpoints
- `GET /admin` - Admin-only access (requires admin role)
- `GET /protected` - Authenticated user access

### Contact Form (Migrated from PHP)
- `POST /contact` - Submit contact form with email sending

### Search (Migrated from PHP)
- `GET /search` - Search functionality for HTML content

### reCAPTCHA (Migrated from PHP)
- `POST /recaptcha/verify` - Verify reCAPTCHA response

### Monitoring
- `GET /health` - Health check
- `GET /metrics` - Overall metrics summary
- `GET /metrics/system` - System metrics (CPU, memory, disk)
- `GET /metrics/requests` - Request metrics

## Security Features

1. **JWT Tokens**: Secure authentication with configurable expiration
2. **Password Hashing**: bcrypt for secure password storage
3. **Role-Based Access**: Different permission levels (admin, user, guest)
4. **Input Validation**: Pydantic models for request validation
5. **Rate Limiting**: Built-in middleware for request monitoring

## Architecture

The backend is organized into several modules:

- `auth.py`: Authentication and authorization logic
- `oauth2.py`: OAuth2 implementation
- `email_service.py`: Email sending functionality
- `search_service.py`: Search capabilities
- `recaptcha_service.py`: reCAPTCHA verification
- `monitoring.py`: System monitoring and metrics
- `main.py`: Main application with API routes

## Monitoring Capabilities

The system provides comprehensive monitoring:

- System metrics (CPU, memory, disk usage)
- Request metrics (response times, success rates, error counts)
- Health checks
- Uptime tracking
- Request history

## Migration from PHP

This implementation migrates the following PHP functionality:

1. **Email Form Processing** (`rd-mailform.php`): Contact form with email sending
2. **Search Functionality** (`rd-search.php`): Full-text search in HTML files
3. **reCAPTCHA Verification** (`reCaptcha.php`): Spam protection

## Configuration

The system uses a configuration file (`backend/config.json`) for email settings:

```json
{
  "useSmtp": false,
  "host": "smtp.gmail.com",
  "port": 587,
  "username": "demo@gmail.com",
  "password": "demopassword",
  "recipientEmail": "demo@gmail.com"
}
```

## Production Considerations

For production deployment:

1. Change the SECRET_KEY environment variable to a strong, unique value
2. Configure proper OAuth2 credentials
3. Set up a production database instead of in-memory storage
4. Configure proper SMTP settings for email delivery
5. Set up proper logging and monitoring
6. Use a production ASGI server like Uvicorn with multiple workers
7. Implement proper backup and recovery procedures