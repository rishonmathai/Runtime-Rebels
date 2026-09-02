from django.urls import path
from .views import ShareLinkCreateView, ShareLinkRevokeView, SharedDocumentAccessView

urlpatterns = [
    path('', ShareLinkCreateView.as_view(), name='share-create-root'),
    path('create/', ShareLinkCreateView.as_view(), name='share-create'),
    path('<uuid:pk>/revoke/', ShareLinkRevokeView.as_view(), name='share-revoke'),
    path('access/<uuid:token>/', SharedDocumentAccessView.as_view(), name='share-access'),
]
