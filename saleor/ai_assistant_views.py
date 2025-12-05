from django.shortcuts import render


def ai_chat_frontend(request, **kwargs):
    """
    Serve the React-based AI Assistant chat interface.
    This view renders a template that loads the webpack bundle.
    """
    return render(request, "ai_assistant/chat.html")
