from django.urls import path

from .views import (PostViewSet,PostCommentsAPIView,RegisterAPIView,LoginAPIView)
post_list = PostViewSet.as_view({
    'get': 'list',
    'post': 'create',
})
post_detail = PostViewSet.as_view({
    'get': 'retrieve',
    'put': 'update',
    'delete': 'destroy',
})
urlpatterns = [
    path('auth/register/', RegisterAPIView.as_view(), name='register'),
    path('auth/login/', LoginAPIView.as_view(), name='login'),
    path('posts/', post_list, name='post-list'),
    path('posts/<int:pk>/', post_detail, name='post-detail'),
    path('posts/<int:pk>/comments/', PostCommentsAPIView.as_view(), name='post-comments'),
]
