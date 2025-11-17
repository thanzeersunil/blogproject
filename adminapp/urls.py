from django.urls import path,include
from . import views

urlpatterns = [
    path('dashboard/',views.admin_dashboard,name='admin_dashboard'),

    path('users/',views.manage_users,name='manage_users'),
    path('users/block/<int:id>/', views.block_user, name='block_user'),
    path('users/unblock/<int:id>/', views.unblock_user, name='unblock_user'),
    path('users/delete/<int:id>/', views.delete_user, name='delete_user'),

    path('posts/', views.manage_posts, name='manage_posts'),
    path('posts/block/<int:id>/', views.block_post, name='block_post'),
    path('posts/unblock/<int:id>/', views.unblock_post, name='unblock_post'),
    path('posts/delete/<int:id>/', views.delete_post, name='delete_post')
]