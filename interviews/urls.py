from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
urlpatterns=[
    path('',views.home,name='home'),
    path('signup/',views.singup,name='signup'),
    path('login/',auth_views.LoginView.as_view(template_name='interviews/login.html'),name='login'),
    path('logout/',auth_views.LogoutView.as_view(),name='logout'),
    path('dashboard/',views.dashboard,name='dashboard'),
    path('session/<int:session_id>/', views.session_detail, name='session_detail'),
    path('progress/', views.progress, name='progress'),
]
