from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("enroll/<int:id>/", views.enroll, name="enroll"),
    path("feedback/<int:id>/", views.add_feedback, name="feedback"),
    path("save-progress/<int:id>/", views.save_progress),
    path("api/courses/", views.api_courses, name="api_courses"),
    path("payment/<int:id>/", views.create_payment, name="payment"),
    path("payment-success/<int:id>/", views.payment_success, name="payment_success"),


]

