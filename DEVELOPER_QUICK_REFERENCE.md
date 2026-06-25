# 🎯 Developer Quick Reference Guide

## Exception Handling

### Using Custom Exceptions

```python
from app.core.exceptions import (
    NotFoundError,
    ValidationError,
    UnauthorizedError,
    ExternalServiceError,
    ConflictError,
)

# Not found (404)
raise NotFoundError("User", "123")

# Validation error (422)
raise ValidationError("Email must be valid", {"field": "email"})

# Unauthorized (401)
raise UnauthorizedError("Authentication required")

# Duplicate resource (409)
raise ConflictError("Email already registered", {"field": "email"})

# External service error (502)
raise ExternalServiceError("Gemini", "Failed to generate response")
```

### Standard Response Format

All errors return this format:
```json
{
  "status": 400,
  "error_code": "validation_error",
  "message": "Friendly error message",
  "details": {"field": "email"},
  "request_id": "req_abc123",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

---

## Logging

### Using Logger

```python
import logging

logger = logging.getLogger(__name__)

# Different log levels
logger.debug("Debug information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error occurred")
logger.critical("Critical error")

# Log with extra fields
logger.info("User logged in", extra={
    "user_id": 123,
    "method": "oauth",
})

# Log exceptions
try:
    risky_operation()
except Exception as e:
    logger.error(f"Operation failed: {e}", exc_info=True)
```

### Log Output Examples

**Development:**
```
2024-01-15 10:30:00 - app.api.chat - INFO - req_abc123 - Processing message
```

**Production (JSON):**
```json
{
  "timestamp": "2024-01-15T10:30:00Z",
  "level": "INFO",
  "logger": "app.api.chat",
  "message": "Processing message",
  "correlation_id": "req_abc123"
}
```

---

## Input Validation

### Validation Pattern

```python
from app.core.exceptions import ValidationError

@router.post("/users")
async def create_user(user_data: UserCreate):
    # Validate required fields
    if not user_data.email:
        raise ValidationError("Email is required", {"field": "email"})
    
    # Validate format
    if "@" not in user_data.email:
        raise ValidationError("Invalid email format", {"field": "email"})
    
    # Validate length
    if len(user_data.password) < 8:
        raise ValidationError("Password must be 8+ characters", {"field": "password"})
    
    # Validation passed, process request
    return create_user_in_db(user_data)
```

### Common Validations

```python
# Email validation
if "@" not in email or "." not in email:
    raise ValidationError("Invalid email", {"field": "email"})

# Password validation
if len(password) < 8:
    raise ValidationError("Password too short", {"field": "password"})

# Content length
if len(content) > 5000:
    raise ValidationError("Content too long", {"field": "content"})

# Required field
if not value or len(value.strip()) == 0:
    raise ValidationError("Field required", {"field": "name"})
```

---

## Database Best Practices

### Connection Handling

```python
from app.db.base import get_db
from sqlalchemy.orm import Session

@router.get("/items")
async def get_items(db: Session = Depends(get_db)):
    # Database connection automatically managed
    items = db.query(Item).all()
    return items
    # Session automatically closed on function exit
```

### Error Handling

```python
@router.post("/items")
async def create_item(item_data: ItemCreate, db: Session = Depends(get_db)):
    try:
        db_item = Item(**item_data.dict())
        db.add(db_item)
        db.commit()
        db.refresh(db_item)
        return db_item
    except Exception as e:
        logger.error(f"Error creating item: {e}", exc_info=True)
        db.rollback()  # Explicit rollback on error
        raise  # Re-raise the exception
```

### Pagination Pattern

```python
@router.get("/items")
async def get_items(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    if limit > 100:
        limit = 100  # Enforce max limit
    
    items = db.query(Item).offset(skip).limit(limit).all()
    return items
```

---

## API Endpoint Template

### Complete Endpoint Example

```python
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import logging

from app.db.base import get_db
from app.core.exceptions import NotFoundError, ValidationError

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("", tags=["Items"])
async def create_item(
    item_data: ItemCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new item.
    
    - **name**: Item name (required)
    - **description**: Item description (optional)
    """
    # 1. Validate input
    if not item_data.name or len(item_data.name.strip()) == 0:
        raise ValidationError("Name cannot be empty", {"field": "name"})
    
    # 2. Log action
    logger.info(f"Creating item: {item_data.name}")
    
    # 3. Perform database operation
    try:
        db_item = Item(**item_data.dict())
        db.add(db_item)
        db.commit()
        db.refresh(db_item)
        
        # 4. Log success
        logger.info(f"Item created: {db_item.id}")
        return db_item
    
    except Exception as e:
        # 5. Handle error
        logger.error(f"Error creating item: {e}", exc_info=True)
        db.rollback()
        raise

@router.get("/{item_id}", tags=["Items"])
async def get_item(item_id: int, db: Session = Depends(get_db)):
    """Get a specific item by ID."""
    item = db.query(Item).filter(Item.id == item_id).first()
    
    if not item:
        raise NotFoundError("Item", str(item_id))
    
    return item

@router.delete("/{item_id}", tags=["Items"])
async def delete_item(item_id: int, db: Session = Depends(get_db)):
    """Delete an item."""
    item = db.query(Item).filter(Item.id == item_id).first()
    
    if not item:
        raise NotFoundError("Item", str(item_id))
    
    try:
        db.delete(item)
        db.commit()
        logger.info(f"Item deleted: {item_id}")
        return {"message": "Item deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting item: {e}", exc_info=True)
        db.rollback()
        raise
```

---

## Configuration

### Environment Variables

```bash
# Required for production
ENVIRONMENT=production
DEBUG=false
JWT_SECRET_KEY=<32+ character secret>
DATABASE_URL=postgresql://user:pass@host:5432/db

# Recommended for production
REDIS_URL=redis://host:6379/0
GEMINI_API_KEY=your_api_key

# Optional customization
CORS_ORIGINS=https://yourdomain.com
LOG_LEVEL=INFO
```

### Accessing Configuration

```python
from app.core.config import settings

# In endpoints or services
log_level = settings.LOG_LEVEL
debug_mode = settings.DEBUG
api_key = settings.GEMINI_API_KEY
```

---

## Security Checklist

When adding new endpoints:

- [ ] Add input validation for all user data
- [ ] Validate data types and formats
- [ ] Check length limits
- [ ] Sanitize file uploads
- [ ] Add appropriate error handling
- [ ] Log security events (login, access errors)
- [ ] Validate authentication/authorization
- [ ] Don't expose sensitive data in errors
- [ ] Use HTTPS only (production)
- [ ] Set appropriate CORS headers

---

## Testing Examples

### Testing Exceptions

```python
def test_not_found_exception():
    with pytest.raises(NotFoundError):
        raise NotFoundError("User", "123")

def test_validation_error():
    with pytest.raises(ValidationError):
        raise ValidationError("Invalid email", {"field": "email"})
```

### Testing Endpoints

```python
def test_create_user(client):
    response = client.post("/api/v1/users", json={
        "email": "test@example.com",
        "password": "secure123",
        "full_name": "Test User"
    })
    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"

def test_create_user_invalid_email(client):
    response = client.post("/api/v1/users", json={
        "email": "invalid-email",
        "password": "secure123",
        "full_name": "Test User"
    })
    assert response.status_code == 422
    assert response.json()["error_code"] == "validation_error"
```

---

## Common Patterns

### Pattern 1: List with Pagination

```python
@router.get("", response_model=List[ItemResponse])
async def list_items(
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    if limit > 100:
        limit = 100
    items = db.query(Item).offset(skip).limit(limit).all()
    return items
```

### Pattern 2: Create with Validation

```python
@router.post("", response_model=ItemResponse)
async def create_item(
    item_data: ItemCreate,
    db: Session = Depends(get_db)
):
    if not item_data.name or len(item_data.name.strip()) == 0:
        raise ValidationError("Name required", {"field": "name"})
    
    try:
        db_item = Item(**item_data.dict())
        db.add(db_item)
        db.commit()
        db.refresh(db_item)
        return db_item
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        db.rollback()
        raise
```

### Pattern 3: Get with Not Found

```python
@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        raise NotFoundError("Item", str(item_id))
    return item
```

### Pattern 4: Update with Validation

```python
@router.put("/{item_id}", response_model=ItemResponse)
async def update_item(
    item_id: int,
    item_data: ItemUpdate,
    db: Session = Depends(get_db)
):
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        raise NotFoundError("Item", str(item_id))
    
    try:
        for field, value in item_data.dict(exclude_unset=True).items():
            setattr(item, field, value)
        db.commit()
        db.refresh(item)
        return item
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        db.rollback()
        raise
```

### Pattern 5: Delete

```python
@router.delete("/{item_id}")
async def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Item).filter(Item.id == item_id).first()
    if not item:
        raise NotFoundError("Item", str(item_id))
    
    try:
        db.delete(item)
        db.commit()
        return {"message": "Deleted successfully"}
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        db.rollback()
        raise
```

---

## Troubleshooting

### Issue: "JWT_SECRET_KEY must be set"
**Solution:** Generate and set in .env:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### Issue: Database connection error
**Solution:** Check DATABASE_URL format and credentials
```bash
postgresql://user:password@localhost:5432/database_name
```

### Issue: Gemini API not responding
**Solution:** Set GEMINI_API_KEY or system uses fallback responses

### Issue: Redis connection error
**Solution:** Redis is optional, system works without it

### Issue: CORS errors in frontend
**Solution:** Update CORS_ORIGINS in .env to match frontend URL

---

## Performance Tips

1. **Use pagination** - Always limit list endpoints
2. **Add indexes** - On frequently queried fields
3. **Use connection pooling** - Already configured
4. **Cache results** - Use Redis when available
5. **Log strategically** - Not every operation, only important ones
6. **Monitor performance** - Check X-Process-Time header

---

## Resources

- Exception Classes: `backend/app/core/exceptions.py`
- Logging Setup: `backend/app/core/logging.py`
- Middleware: `backend/app/core/middleware.py`
- Configuration: `backend/app/core/config.py`
- Database: `backend/app/db/base.py`
- Examples: Any endpoint file in `backend/app/api/v1/endpoints/`

---

**Last Updated:** 2024-01-15
**Version:** 1.0
**Status:** Production Ready