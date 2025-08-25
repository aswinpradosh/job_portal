from django.urls import path
from . import views

urlpatterns = [
   
    path('', views.home, name='home'),
    path('jobs/', views.job_list, name='job_list'),


    path('jobseeker/register/', views.jobseeker_register, name='jobseeker_register'),
    path('jobposter/register/', views.jobposter_register, name='jobposter_register'),

    path('jobseeker/login/', views.jobseeker_login, name='jobseeker_login'),
    path('jobposter/login/', views.jobposter_login, name='jobposter_login'),

    path('logout/', views.logout_view, name='logout'),

    path('jobseeker/dashboard/', views.jobseeker_dashboard, name='jobseeker_dashboard'),
    path('jobposter/dashboard/', views.jobposter_dashboard, name='jobposter_dashboard'),

    path('job/<int:job_id>/applicants/', views.job_applicants, name='job_applicants'),

    path('applicant/profile/<int:seeker_id>/', views.applicant_profile_view, name='applicant_profile'),
    path('jobs/<int:job_id>/', views.job_detail, name='job_detail'),
    path('jobs/<int:job_id>/apply/', views.apply_to_job, name='apply_to_job'),
    path('custom-admin/', views.custom_admin_view, name='custom_admin'),
    path('custom-admin/', views.custom_admin_dashboard, name='custom_admin_dashboard'),
    path('custom-admin/jobposter/<int:poster_id>/edit/', views.edit_job_poster, name='edit_job_poster'),
    path('custom-admin/jobseeker/<int:seeker_id>/edit/', views.edit_job_seeker, name='edit_job_seeker'),
    path('custom-admin/job/<int:job_id>/edit/', views.edit_job, name='edit_job'),

    


]
