from django.db.models import Q
from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import PermissionDenied, NotFound
from rest_framework.response import Response
from rest_framework import status
from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny


from .models import Post, Comment
from .serializers import PostSerializer, CommentSerializer

class PostViewSet(ModelViewSet):
    serializer_class = PostSerializer

    def get_queryset(self):
        if not self.request.user.is_authenticated:
            return Post.objects.filter(is_published=True)
        return Post.objects.filter(
            Q(is_published=True) | Q(author=self.request.user)
        )

    def perform_create(self, serializer):
        if not self.request.user.is_authenticated:
            raise PermissionDenied("Нужно авторизоваться.")
        serializer.save(author=self.request.user)

    def perform_update(self, serializer):
        if serializer.instance.author != self.request.user:
            raise PermissionDenied("Можно менять только свои посты.")
        serializer.save()

    def destroy(self, request, *args, **kwargs):
        post = self.get_object()
        if post.author != request.user:
            raise PermissionDenied("Можно удалять только свои посты.")
        return super().destroy(request, *args, **kwargs)

class PostCommentsAPIView(APIView):

    def get_post(self, pk):
        try:
            return Post.objects.get(pk=pk)
        except Post.DoesNotExist:
            raise NotFound("Пост не найден")

    def get(self, request, pk):
        post = self.get_post(pk)

        if not post.is_published and post.author != request.user:
            raise NotFound("Пост не найден")

        if not request.user.is_authenticated:
            comments = Comment.objects.filter(
                post=post,
                is_approved=True
            )
        else:
            comments = Comment.objects.filter(
                Q(post=post, is_approved=True) |
                Q(post=post, author=request.user)
            )

        serializer = CommentSerializer(comments, many=True)
        return Response(serializer.data)

    def post(self, request, pk):

        if not request.user.is_authenticated:
            raise PermissionDenied("Нужно авторизоваться")

        post = self.get_post(pk)

        if not post.is_published and post.author != request.user:
            raise PermissionDenied("Нельзя комментировать")

        serializer = CommentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        serializer.save(
            author=request.user,
            post=post
        )
        return Response(serializer.data, status=201)


class RegisterAPIView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):

        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:
            return Response({"error": "Введите username и password"}, status=400)

        if User.objects.filter(username=username).exists():
            return Response({"error": "User exists"}, status=400)
        user = User.objects.create_user(
            username=username,
            password=password
        )
        token = Token.objects.create(user=user)
        return Response({
            "user_id": user.id,
            "token": token.key
        })


class LoginAPIView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):

        username = request.data.get("username")
        password = request.data.get("password")

        user = authenticate(
            username=username,
            password=password
        )

        if not user:
            return Response({"error": "Invalid credentials"}, status=401)

        token, _ = Token.objects.get_or_create(user=user)

        return Response({
            "token": token.key
        })
