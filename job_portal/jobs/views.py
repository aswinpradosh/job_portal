from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import JobSeeker, JobPoster, Job, Application, Achievement
from django.contrib.auth.decorators import user_passes_test
from django.db.models import Q
from .forms import (
    JobSeekerRegisterForm, JobPosterRegisterForm, JobSeekerProfileForm,
    AchievementForm, JobPostForm, JobPosterProfileForm, ApplicationForm
)
from django.contrib.auth.forms import AuthenticationForm



# Home page
def home(request):
    return render(request, 'jobs/home.html')

# JobSeeker registration
def jobseeker_register(request):
    if request.method == 'POST':
        form = JobSeekerRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            JobSeeker.objects.create(user=user)
            messages.success(request, "JobSeeker registration successful! Please log in.")
            return redirect('jobseeker_login')
    else:
        form = JobSeekerRegisterForm()
    return render(request, 'jobs/jobseeker_register.html', {'form': form})

# JobPoster registration
def jobposter_register(request):
    if request.method == 'POST':
        form = JobPosterRegisterForm(request.POST)
        profile_form = JobPosterProfileForm(request.POST)
        if form.is_valid() and profile_form.is_valid():
            user = form.save()
            profile = profile_form.save(commit=False)
            profile.user = user
            profile.save()
            messages.success(request, "JobPoster registration successful! Please log in.")
            return redirect('jobposter_login')
    else:
        form = JobPosterRegisterForm()
        profile_form = JobPosterProfileForm()
    return render(request, 'jobs/jobposter_register.html', {'form': form, 'profile_form': profile_form})

# Login views
def jobseeker_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if hasattr(user, 'jobseeker'):
                login(request, user)
                messages.success(request, "Logged in successfully.")
                return redirect('jobseeker_dashboard')
            else:
                messages.error(request, "Please use Job Poster login.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'jobs/jobseeker_login.html', {'form': form})

def jobposter_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            if hasattr(user, 'jobposter'):
                login(request, user)
                messages.success(request, "Logged in successfully.")
                return redirect('jobposter_dashboard')
            else:
                messages.error(request, "Please use Job Seeker login.")
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'jobs/jobposter_login.html', {'form': form})

# Logout view
def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('home')

# JobSeeker dashboard and profile management

@login_required
def jobseeker_dashboard(request):
    seeker = get_object_or_404(JobSeeker, user=request.user)
    achievements = seeker.achievements.order_by('-posted_at')

    if request.method == 'POST':
        profile_form = JobSeekerProfileForm(request.POST, request.FILES, instance=seeker)
        ach_form = AchievementForm(request.POST, request.FILES)  # Include FILES to handle photo upload

        if 'update_profile' in request.POST and profile_form.is_valid():
            profile_form.save()
            messages.success(request, "Profile updated.")
            return redirect('jobseeker_dashboard')

        elif 'add_achievement' in request.POST and ach_form.is_valid():
            achievement = ach_form.save(commit=False)
            achievement.seeker = seeker
            achievement.save()
            messages.success(request, "Achievement added.")
            return redirect('jobseeker_dashboard')
    else:
        profile_form = JobSeekerProfileForm(instance=seeker)
        ach_form = AchievementForm()

    return render(request, 'jobs/jobseeker_dashboard.html', {
        'profile_form': profile_form,
        'ach_form': ach_form,
        'achievements': achievements,
        'seeker': seeker,
    })


# JobPoster dashboard to post jobs and view applications
@login_required
def jobposter_dashboard(request):
    poster = get_object_or_404(JobPoster, user=request.user)
    jobs = poster.jobs.all()
    if request.method == 'POST':
        job_form = JobPostForm(request.POST)
        if job_form.is_valid():
            job = job_form.save(commit=False)
            job.posted_by = poster
            job.save()
            messages.success(request, "Job posted successfully.")
            return redirect('jobposter_dashboard')
    else:
        job_form = JobPostForm()
    return render(request, 'jobs/jobposter_dashboard.html', {
        'job_form': job_form,
        'jobs': jobs,
    })

# List all jobs for jobseeker to browse/apply
@login_required
def job_list(request):
    jobs = Job.objects.all().order_by('-posted_at')
    return render(request, 'jobs/job_list.html', {'jobs': jobs})

# Job detail page, shows 'apply' link for seekers
@login_required
@login_required
def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    applications = job.applications.all()  # For poster/applicants list
    # Check if current user is a seeker and has applied
    has_applied = False
    if hasattr(request.user, 'jobseeker'):
        seeker = request.user.jobseeker
        has_applied = job.applications.filter(seeker=seeker).exists()
    return render(request, 'jobs/job_detail.html', {
        'job': job,
        'has_applied': has_applied,
        'applications': applications
    })

# JobSeeker applies for a job
@login_required
def apply_to_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    seeker = get_object_or_404(JobSeeker, user=request.user)

    # Prevent duplicate application
    if Application.objects.filter(job=job, seeker=seeker).exists():
        messages.warning(request, "You have already applied for this job.")
        return redirect('job_detail', job_id=job.id)

    if request.method == "POST":
        form = ApplicationForm(request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.seeker = seeker
            application.save()
            messages.success(request, "Application submitted successfully!")
            return redirect('job_detail', job_id=job.id)
    else:
        form = ApplicationForm()
    return render(request, 'jobs/apply_to_job.html', {
        'job': job,
        'form': form,
    })



# JobPoster views applicants for the job
@login_required
def job_applicants(request, job_id):
    poster = get_object_or_404(JobPoster, user=request.user)
    job = get_object_or_404(Job, id=job_id, posted_by=poster)
    applications = job.applications.select_related('seeker').all()
    return render(request, 'jobs/job_applicants.html', {
        'job': job,
        'applications': applications,
    })

# View applicant profile (JobSeeker profile + achievements)
@login_required
def applicant_profile_view(request, seeker_id):
    seeker = get_object_or_404(JobSeeker, id=seeker_id)
    achievements = seeker.achievements.order_by('-posted_at')
    return render(request, 'jobs/applicant_profile.html', {
        'seeker': seeker,
        'achievements': achievements,
    })

@user_passes_test(lambda u: u.is_staff)
def custom_admin_view(request):
    # Add data you want to display here, for example, pass all users or jobs
    context = {
        # 'users': User.objects.all(),
        # 'jobs': Job.objects.all(),
    }
    return render(request, 'custom_admin.html', context)
def is_staff_user(user):
    return user.is_authenticated and user.is_staff

@user_passes_test(is_staff_user)
def custom_admin_dashboard(request):
    job_posters = JobPoster.objects.all()
    job_seekers = JobSeeker.objects.all()
    jobs = Job.objects.all()
    context = {
        'job_posters': job_posters,
        'job_seekers': job_seekers,
        'jobs': jobs,
    }
    return render(request, 'jobs/custom_admin_dashboard.html', context)

@user_passes_test(is_staff_user)
def edit_job_poster(request, poster_id):
    poster = get_object_or_404(JobPoster, id=poster_id)
    if request.method == 'POST':
        form = JobPosterProfileForm(request.POST, request.FILES, instance=poster)
        if form.is_valid():
            form.save()
            return redirect('custom_admin_dashboard')
    else:
        form = JobPosterProfileForm(instance=poster)
    return render(request, 'jobs/edit_job_poster.html', {'form': form})

@user_passes_test(is_staff_user)
def edit_job_seeker(request, seeker_id):
    seeker = get_object_or_404(JobSeeker, id=seeker_id)
    if request.method == 'POST':
        form = JobSeekerProfileForm(request.POST, request.FILES, instance=seeker)
        if form.is_valid():
            form.save()
            return redirect('custom_admin_dashboard')
    else:
        form = JobSeekerProfileForm(instance=seeker)
    return render(request, 'jobs/edit_job_seeker.html', {'form': form})

@user_passes_test(is_staff_user)
def edit_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.method == 'POST':
        form = JobPostForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            return redirect('custom_admin_dashboard')
    else:
        form = JobPostForm(instance=job)
    return render(request, 'jobs/edit_job.html', {'form': form})
def is_staff_user(user):
    return user.is_authenticated and user.is_staff
@user_passes_test(is_staff_user)
def custom_admin_dashboard(request):
    # your admin dashboard code
    ...
@user_passes_test(is_staff_user)
def edit_job_poster(request, poster_id):
    ...

@user_passes_test(is_staff_user)
def edit_job_seeker(request, seeker_id):
    ...

@user_passes_test(is_staff_user)
def edit_job(request, job_id):
    ...
LOGIN_URL = '/login/'  # or whichever url your login view uses
@login_required
def job_list(request):
    query = request.GET.get('q', '')  # Get the search query from URL parameters
    if query:
        jobs = Job.objects.filter(
            Q(title__icontains=query) | 
            Q(description__icontains=query) | 
            Q(posted_by__company_name__icontains=query)
        ).order_by('-posted_at')
    else:
        jobs = Job.objects.all().order_by('-posted_at')
    return render(request, 'jobs/job_list.html', {'jobs': jobs, 'query': query})