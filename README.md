Запуск python -m venv venv source venv/bin/activate pip install django djangorestframework python manage.py migrate python manage.py runserver

Аутентификация Регистрация POST /api/v1/auth/register/ Логин POST /api/v1/auth/login/ Ответ: { "token": "your_token" } Header: Authorization: Token your_token Эндпоинты GET /api/v1/posts/ POST /api/v1/posts/ GET /api/v1/posts/{id}/ PUT /api/v1/posts/{id}/ DELETE /api/v1/posts/{id}/ GET /api/v1/posts/{id}/comments/ POST /api/v1/posts/{id}/comments/
