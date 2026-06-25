"""Import all models so SQLAlchemy registers them."""
from app.models.user import User, UserRole, UserStatus
from app.models.token import RefreshToken, PasswordResetToken, EmailVerificationToken
from app.models.ai_provider import AIProvider, ProviderType
from app.models.conversation import Conversation, Message, MessageRole, ConversationStatus
from app.models.notification import Notification, NotificationType
from app.models.audit_log import AuditLog
from app.models.file import UploadedFile, UserSetting, SystemSetting

__all__ = [
    "User", "UserRole", "UserStatus",
    "RefreshToken", "PasswordResetToken", "EmailVerificationToken",
    "AIProvider", "ProviderType",
    "Conversation", "Message", "MessageRole", "ConversationStatus",
    "Notification", "NotificationType",
    "AuditLog",
    "UploadedFile", "UserSetting", "SystemSetting",
]
