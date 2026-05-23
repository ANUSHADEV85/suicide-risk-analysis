"""
URL configuration for suicide project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path

from myapp import views

urlpatterns = [
    path('login_get/',views.login_get,name='login'),
    path('login_post/',views.login_post,name='login_post'),
    path('logout/',views.logout_view,name='logout'),
    path('Admin_home/',views.Admin_home,name='Admin_home'),
    path('view_user/',views.view_user,name='view_user'),
    path('view_posts_admin/',views.view_posts_admin,name='view_posts_admin'),
    path('View_complaints/',views.View_complaints,name='View_complaints'),
    path('send_reply/<id>',views.send_reply,name='send_reply'),
    path('send_reply_post/',views.send_reply_post,name='send_reply_post'),
    path('Feedback/',views.Feedback,name='Feedback'),
    path('change_password/',views.change_password,name='change_password'),
    path('registration_view/', views.registration_view, name='registration'),
    path('view_profile/', views.view_profile, name='view_profile'),
    path('edit_profile/', views.edit_profile, name='edit_profile'),
    path('userhome/', views.userhome, name='userhome'),
    path('send_complaint/', views.send_complaint, name='send_complaint'),
    path('view_reply/',views.view_reply, name='view_reply'),
    path('view_feedback_user/',views.view_feedback_user, name='view_reply'),
    path('send_feedback/',views.send_feedback, name='view_reply'),
    path('add_post/',views.add_post, name='add_post'),
    path('view_post/',views.view_post, name='view_post'),
    path('view_others_post/',views.view_others_post, name='view_others_post'),
    path('delete_post/<id>',views.delete_post, name='delete_post'),
    path('edit_post/<id>',views.edit_post, name='edit_post'),
    path('edit_posts_po/',views.edit_posts_po, name='edit_posts_po'),
    path('like_post/<int:pid>', views.like_post, name='like_post'),
    path('user_addcomment/', views.user_addcomment, name='user_addcomment'),
    path('view_comments/<id>', views.view_comments, name='view_comments'),
    path('view_other_user/', views.view_other_user, name='view_other_user'),
    path('add_reply/', views.add_reply, name='add_reply'),
    path('view_my_requests/', views.view_my_requests, name='view_my_requests'),
    path('view_other_users_profile/<id>', views.view_other_users_profile, name='view_other_users_profile'),
    path('send_follow_request/<id>/', views.send_follow_request, name='view_other_users_profile'),
    path('accept_request/<id>/', views.accept_request, name='accept_request'),
    path('reject_request/<id>/', views.reject_request, name='reject_request'),
    path('user_change_paasword/',views.user_change_paasword,name='user_change_paasword'),
]
