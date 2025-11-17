from django.urls import path
from . import views

urlpatterns = [
    path("index/",views.index),
    path("",views.login_user,name='login'),
    path("login/", views.login_user, name='login'),
    path("register/",views.register,name='register'),
    path("home/",views.home,name='home'),
    path("profile/",views.profile,name='profile'),
    path('logout/', views.logout_user, name='logout'),
    path('my_blogs/', views.my_blogs, name='my_blogs'),
    path('create_blog/', views.create_blog, name='create_blog'),
    path('edit_blog/<int:id>/', views.edit_blog, name='edit_blog'),
    path('blog/<int:id>/', views.blog_detail, name='blog_detail'),
    path('delete_blog/<int:id>/', views.delete_blog, name='delete_blog'),
    path('edit_comment/<int:id>/', views.edit_comment, name='edit_comment'),
    path('delete_comment/<int:id>/', views.delete_comment, name='delete_comment'),
    path('forgot_password/', views.forgot_password, name='forgot_password')
]