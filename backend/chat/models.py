# chat/models.py
"""Models for the chat app."""

from uuid import uuid4
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()


def deserialize_user(user):
    """Serialize user instance to a dict."""
    return {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
    }


class TrackableDateModel(models.Model):
    """Abstract model to track creation/update dates."""
    create_date = models.DateTimeField(auto_now_add=True)
    update_date = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


def _generate_unique_uri():
    """Generates a unique 15-char uri for the chat session."""
    return str(uuid4()).replace('-', '')[:15]


class ChatSession(TrackableDateModel):
    """
    A Chat Session.
    `uri` is a short unique token (not a URL), used to identify/join the room.
    """
    owner = models.ForeignKey(User, on_delete=models.PROTECT, related_name='owned_sessions')
    uri = models.CharField(max_length=15, unique=True, default=_generate_unique_uri)

    def __str__(self):
        return f"{self.uri} (owner={self.owner})"


class ChatSessionMessage(TrackableDateModel):
    """Store messages for a session."""
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='chat_messages')
    chat_session = models.ForeignKey(
        ChatSession, related_name='messages', on_delete=models.PROTECT
    )
    message = models.TextField(max_length=2000)

    def __str__(self):
        return f"[{self.chat_session.uri}] {self.user.username}: {self.message[:30]}"

    def to_json(self):
        """Serialize message to dict."""
        return {'user': deserialize_user(self.user), 'message': self.message}


class ChatSessionMember(TrackableDateModel):
    """Store all users in a chat session."""
    chat_session = models.ForeignKey(
        ChatSession, related_name='members', on_delete=models.PROTECT
    )
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='chat_memberships')

    class Meta:
        unique_together = ('chat_session', 'user')  # aynı odaya aynı kullanıcı bir kez eklenir

    def __str__(self):
        return f"{self.user} in {self.chat_session.uri}"
