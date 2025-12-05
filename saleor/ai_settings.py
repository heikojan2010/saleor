"""
Django AI Assistant and MCP Server configuration for Saleor
"""
import os
from typing import Optional
from ninja.security import HttpBearer
import graphene


# ==========================================
# Django AI Assistant Configuration
# ==========================================

# Add django_ai_assistant, mcp_server, and webpack_loader to INSTALLED_APPS
AI_INSTALLED_APPS = [
    "django_ai_assistant",
    "mcp_server",
    "webpack_loader",
]


class SaleorJWTAuth(HttpBearer):
    """
    Custom authentication for AI Assistant that integrates with Saleor's JWT system.
    Validates JWT tokens and loads the authenticated user.
    """
    def authenticate(self, request, token: Optional[str]):
        if not token:
            # Allow unauthenticated requests in development
            if os.environ.get("AI_ASSISTANT_ALLOW_ANONYMOUS", "false").lower() == "true":
                from django.contrib.auth.models import AnonymousUser
                request.user = AnonymousUser()
                return request
            return None

        try:
            # Decode JWT token using Saleor's JWT utilities
            from saleor.core.jwt import jwt_decode_with_exception_handler
            from django.contrib.auth import get_user_model

            payload = jwt_decode_with_exception_handler(token)
            if not payload:
                return None

            # Extract user ID from token
            user_id_global = payload.get("user_id")
            if not user_id_global:
                return None

            # Parse global ID to get the database ID
            _, user_id = graphene.Node.from_global_id(user_id_global)

            # Load user from database
            User = get_user_model()
            user = User.objects.filter(id=user_id).first()

            if not user:
                return None

            # Validate JWT token key
            if user.jwt_token_key != payload.get("token"):
                return None

            # Attach user to request
            request.user = user
            return request

        except Exception as e:
            # Log error for debugging
            import logging
            logging.warning(f"JWT authentication failed: {e}")
            return None


# Custom API initialization function compatible with django-ninja 1.5.x
def init_api_compatible():
    """
    Initialize NinjaAPI with Saleor JWT authentication.
    Uses custom auth class that validates Saleor JWT tokens.
    """
    from django_ai_assistant import PACKAGE_NAME, VERSION
    from django_ai_assistant.api.views import API

    return API(
        title=PACKAGE_NAME,
        version=VERSION,
        urls_namespace="django_ai_assistant",
        auth=SaleorJWTAuth(),
        # Note: csrf parameter removed for django-ninja 1.5+ compatibility
    )


# Django AI Assistant permissions
# Note: Using allow_all permissions for now. You can customize these to match your security requirements.
# For example, change to "owns_thread" to restrict users to only their own threads.
AI_ASSISTANT_INIT_API_FN = "saleor.ai_settings.init_api_compatible"
AI_ASSISTANT_CAN_CREATE_THREAD_FN = "django_ai_assistant.permissions.allow_all"
AI_ASSISTANT_CAN_VIEW_THREAD_FN = "django_ai_assistant.permissions.allow_all"
AI_ASSISTANT_CAN_UPDATE_THREAD_FN = "django_ai_assistant.permissions.allow_all"
AI_ASSISTANT_CAN_DELETE_THREAD_FN = "django_ai_assistant.permissions.allow_all"
AI_ASSISTANT_CAN_CREATE_MESSAGE_FN = "django_ai_assistant.permissions.allow_all"
AI_ASSISTANT_CAN_UPDATE_MESSAGE_FN = "django_ai_assistant.permissions.allow_all"
AI_ASSISTANT_CAN_DELETE_MESSAGE_FN = "django_ai_assistant.permissions.allow_all"
AI_ASSISTANT_CAN_RUN_ASSISTANT = "django_ai_assistant.permissions.allow_all"

# ==========================================
# Ollama LLM Configuration
# ==========================================

# Ollama server URL
OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://ollama:11434")
OLLAMA_DEFAULT_MODEL = os.environ.get("OLLAMA_DEFAULT_MODEL", "llama3.2:3b")

# OpenAI-compatible configuration for Ollama
# django-ai-assistant uses langchain_openai.ChatOpenAI which supports OpenAI-compatible endpoints
# Set these environment variables so ChatOpenAI connects to Ollama instead of OpenAI
OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "ollama")  # Ollama doesn't require a real key
OPENAI_API_BASE = os.environ.get("OPENAI_API_BASE", f"{OLLAMA_HOST}/v1")

# Note: When creating AI Assistants, use model names that Ollama supports, such as:
# - "llama3.2:3b" (fast, efficient)
# - "llama3.2:7b" (better quality)
# - "mistral:7b" (alternative)
# Check available models with: docker-compose exec ollama ollama list

# ==========================================
# MCP Server Configuration
# ==========================================

# MCP Server authentication classes
DJANGO_MCP_AUTHENTICATION_CLASSES = [
    'rest_framework.authentication.SessionAuthentication',
    'rest_framework.authentication.BasicAuthentication',
]

# MCP Server settings
MCP_SERVER_ENABLED = os.environ.get("MCP_SERVER_ENABLED", "true").lower() == "true"
MCP_SERVER_HOST = os.environ.get("MCP_SERVER_HOST", "0.0.0.0")
MCP_SERVER_PORT = int(os.environ.get("MCP_SERVER_PORT", "8001"))

# ==========================================
# Webpack Loader Configuration for React Frontend
# ==========================================

# Get PROJECT_ROOT from parent directory of this file
import pathlib
_AI_SETTINGS_DIR = pathlib.Path(__file__).parent
_PROJECT_ROOT = _AI_SETTINGS_DIR.parent

WEBPACK_LOADER = {
    'DEFAULT': {
        'CACHE': os.environ.get("DEBUG", "True").lower() != "true",
        'STATS_FILE': str(_PROJECT_ROOT / 'frontend' / 'webpack-stats.json'),
        'POLL_INTERVAL': 0.1,
        'IGNORE': [r'.+\.hot-update.js', r'.+\.map'],
    }
}

# In production, you'll need to run: cd frontend && pnpm install && pnpm build
# In development, run the webpack dev server: cd frontend && pnpm start
