from django.urls import path

from . import views

urlpatterns = [
    path("csrf/", views.csrf_cookie, name="csrf_cookie"),
    path("auth/register/", views.register_view, name="register"),
    path("auth/login/", views.login_view, name="login"),
    path("auth/logout/", views.logout_view, name="logout"),
    path("auth/me/", views.me_view, name="me"),
    path("notices/", views.notices_view, name="notices"),
    path("notices/<int:notice_id>/", views.notice_detail_view, name="notice_detail"),
    path("notices/<int:notice_id>/respond/", views.respond_view, name="respond_notice"),
    path("notices/<int:notice_id>/complete/", views.mark_complete_view, name="mark_complete"),
    path("my-notices/", views.my_notices_view, name="my_notices"),
]
