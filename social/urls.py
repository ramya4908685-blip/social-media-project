from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('create-post/', views.create_post, name='create_post'),

    path('profile/', views.profile, name='profile'),

    path('like/<int:post_id>/', views.like_post, name='like'),
    path('comment/<int:post_id>/', views.comment_post, name='comment'),

    path('edit/<int:post_id>/', views.edit_post, name='edit'),
    path('delete/<int:post_id>/', views.delete_post, name='delete'),

    path('follow/<int:user_id>/', views.follow_user, name='follow'),
    path('unfollow/<int:user_id>/', views.unfollow_user, name='unfollow'),
    path('edit-profile/', views.edit_profile, name='edit_profile'),

    
    path('edit-profile/', views.edit_profile, name='edit_profile'),
    path('edit-post/<int:post_id>/', views.edit_post, name='edit_post'),
    path('delete-post/<int:post_id>/', views.delete_post, name='delete_post'),

    path('search/', views.search, name='search'),
]
