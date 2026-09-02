
from django.db import models
from apps.common.models import BaseModel

class ChatSession(BaseModel):
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'chat_sessions'

class ChatMessage(BaseModel):
    session = models.ForeignKey(ChatSession, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=20)
    message = models.TextField()
    message_type = models.CharField(max_length=50)
    
    class Meta:
        db_table = 'chat_messages'
        ordering = ['created_at']
