from django.urls import path
from . import views

urlpatterns = [
    path('',views.index),
    path('open_signup', views.open_signup, name="open_signup"),
    path('signup', views.signup, name="signup"),
    path('open_signin', views.open_signin, name="open_signin"),
    path('signin', views.signin, name="signin"),
    path('signout', views.signout, name="signout"),
    path('admin', views.admin, name="admin"),
    path('open_add_job', views.open_add_job, name="open_add_job"),
    path('add_job', views.add_job, name="add_job"),
    path('show_job', views.show_job, name="show_job"),
    path('open_update_job/<int:job_id>/', views.open_update_job, name='open_update_job'),
    path('update_job/<int:job_id>/', views.update_job, name='update_job'),
    path('delete_job/<int:job_id>/', views.delete_job, name='delete_job'),
    path('manage_job/<int:job_id>/', views.manage_job, name='manage_job')
]
