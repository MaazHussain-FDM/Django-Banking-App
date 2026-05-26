from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("signup/", views.signup, name="signup"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("", views.dashboard, name="dashboard"),
    path("register/", views.register_account, name="register"),
    path("business/create/", views.create_business_account, name="create_business"),
    path("business/<str:account_number>/credentials/", views.business_credentials, name="business_credentials"),
    path("business/login/", views.business_login, name="business_login"),
    path("business/logout/", views.business_logout, name="business_logout"),
    path("business/portal/", views.business_dashboard, name="business_dashboard"),
    path("business/portal/request-transaction/", views.business_request_transaction, name="business_request_transaction"),
    path("<str:account_number>/", views.account_detail, name="account_detail"),
    path("<str:account_number>/deposit/", views.deposit, name="deposit"),
    path("<str:account_number>/withdraw/", views.withdraw, name="withdraw"),
    path(
        "<str:account_number>/requests/<int:request_id>/decide/",
        views.decide_business_request,
        name="decide_business_request",
    ),
    path("<str:account_number>/transactions/", views.transaction_history, name="transactions"),
]
