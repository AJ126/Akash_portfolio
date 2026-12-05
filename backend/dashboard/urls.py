from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.home, name="home"),
    path("projects/", views.project_list, name="project_list"),
    path("projects/new/", views.project_create, name="project_create"),
    path("projects/<int:pk>/edit/", views.project_update, name="project_update"),
    path("projects/<int:pk>/delete/", views.project_delete, name="project_delete"),
    path("applications/", views.job_application_list, name="job_application_list"),
    path("applications/new/", views.job_application_create, name="job_application_create"),
    path(
        "applications/<int:pk>/edit/",
        views.job_application_update,
        name="job_application_update",
    ),
    path(
        "applications/<int:pk>/delete/",
        views.job_application_delete,
        name="job_application_delete",
    ),
    path("gmail/", views.gmail_home, name="gmail_home"),
    path("gmail/connect/", views.gmail_connect, name="gmail_connect"),
    path("gmail/callback/", views.gmail_callback, name="gmail_callback"),
    path("gmail/inbox/", views.gmail_inbox, name="gmail_inbox"),
    path("gmail/sent/", views.gmail_sent, name="gmail_sent"),
    path("gmail/messages/<str:message_id>/", views.gmail_message_detail, name="gmail_message_detail"),
    path("gmail/compose/", views.gmail_compose, name="gmail_compose"),
    path("gmail/disconnect/", views.gmail_disconnect, name="gmail_disconnect"),
    path("messages/", views.message_list, name="message_list"),
    path("messages/<int:pk>/", views.message_detail, name="message_detail"),
    path("sign-out/", views.sign_out, name="sign_out"),
]
