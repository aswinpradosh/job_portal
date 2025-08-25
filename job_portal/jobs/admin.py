from django.contrib import admin
from .models import JobSeeker, JobPoster, Job, Application, Achievement

class AchievementInline(admin.TabularInline):
    model = Achievement
    extra = 0

@admin.register(JobSeeker)
class JobSeekerAdmin(admin.ModelAdmin):
    list_display = ('user', 'bio', 'photo')
    inlines = [AchievementInline]

@admin.register(JobPoster)
class JobPosterAdmin(admin.ModelAdmin):
    list_display = ('user', 'company_name')

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('title', 'posted_by', 'posted_at')

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('job', 'seeker', 'applied_at')

@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ('title', 'seeker', 'posted_at')
