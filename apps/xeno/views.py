
from rest_framework.views import APIView
from rest_framework import generics
from rest_framework.response import Response
from .models import ChatSession, ChatMessage
from .serializers import ChatRequestSerializer, ChatResponseSerializer, ChatMessageSerializer
from .services import get_chat_provider

class XenoChatView(APIView):
    def post(self, request):
        req_serializer = ChatRequestSerializer(data=request.data)
        req_serializer.is_valid(raise_exception=True)
        user_msg = req_serializer.validated_data['message']
        
        session, _ = ChatSession.objects.get_or_create(user=request.user, is_active=True)
        ChatMessage.objects.create(session=session, role='user', message=user_msg, message_type='general')
        
        provider = get_chat_provider()
        res_data = provider.get_response(user_msg)
        bot_reply = res_data.get('message', '') if isinstance(res_data, dict) else res_data[0]
        msg_type = res_data.get('type', 'general') if isinstance(res_data, dict) else res_data[1]
        
        ChatMessage.objects.create(session=session, role='assistant', message=bot_reply, message_type=msg_type)
        
        res_serializer = ChatResponseSerializer(data={'assistant_name': 'Xeno', 'message': bot_reply, 'type': msg_type})
        res_serializer.is_valid(raise_exception=True)
        return Response(res_serializer.data)

class XenoChatHistoryView(generics.ListAPIView):
    serializer_class = ChatMessageSerializer
    def get_queryset(self):
        session = ChatSession.objects.filter(user=self.request.user, is_active=True).first()
        if session:
            return ChatMessage.objects.filter(session=session).order_by('-created_at')[:50]
        return ChatMessage.objects.none()
