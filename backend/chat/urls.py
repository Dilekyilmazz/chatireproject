from django.urls import path
from .views import ChatSessionView, ChatSessionMessageView

urlpatterns = [
    path('chats/', ChatSessionView.as_view()),                    
    path('chats/<str:uri>/', ChatSessionView.as_view()),          
    path('chats/<str:uri>/messages/', ChatSessionMessageView.as_view()),
]
