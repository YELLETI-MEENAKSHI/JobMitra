from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from .models import Customer, JobNotification, Job


def index(request):
    return render(request, 'delivery/index.html')


def open_signup(request):
    return render(request, 'delivery/signup.html')


def signup(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        email = request.POST.get('email')
        mobile = request.POST.get('mobile')
        address = request.POST.get('address')

        if Customer.objects.filter(username=username).exists():
            return HttpResponse("Duplicate Username. Please choose a different username.")

        Customer.objects.create(
            username=username,
            password=password,
            email=email,
            mobile=mobile,
            address=address,
        )
        return render(request, 'delivery/signin.html')
    return render(request, 'delivery/signup.html')


def open_signin(request):
    return render(request, 'delivery/signin.html')


def signin(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            Customer.objects.get(username=username, password=password)
            if username and username.lower() == 'admin':
                return render(request, 'delivery/admin.html')
            else:
                job = JobNotification.objects.all()
            return render(request, 'delivery/jobseeker.html',{"job": job, "username": username})
        except Customer.DoesNotExist:
            return HttpResponse("Invalid username or password. Please try again.")
    return render(request, 'delivery/signin.html')


def signout(request):
    request.session.flush()
    return redirect('open_signin')


def open_add_job(request):
    return render(request, 'delivery/add_job.html')


def add_job(request):
    if request.method == 'POST':
        job_title = request.POST.get('job_title')
        company_name = request.POST.get('company_name')
        job_description = request.POST.get('job_description')
        job_role = request.POST.get('job_role')
        required_skills = request.POST.get('required_skills')
        experience_required = request.POST.get('experience_required')
        job_location = request.POST.get('job_location')
        employment_type = request.POST.get('employment_type')
        salary_package = request.POST.get('salary_package')
        number_of_openings = request.POST.get('number_of_openings') or 1
        application_deadline = request.POST.get('application_deadline') or None
        apply_link = request.POST.get('apply_link') or ''
        job_status = request.POST.get('job_status') or 'Active'
        company_logo = request.POST.get('company_logo') or ''

        if JobNotification.objects.filter(job_title=job_title, company_name=company_name).exists():
            return HttpResponse("Duplicate Job Notification. Please choose a different job title or company name.")

        JobNotification.objects.create(
            job_title=job_title,
            company_name=company_name,
            job_description=job_description,
            job_role=job_role,
            required_skills=required_skills,
            experience_required=experience_required,
            job_location=job_location,
            employment_type=employment_type,
            salary_package=salary_package,
            number_of_openings=number_of_openings,
            application_deadline=application_deadline,
            apply_link=apply_link,
            job_status=job_status,
            company_logo=company_logo,
        )

        return redirect('show_job')
    return render(request, 'delivery/add_job.html')


def admin(request):
    return render(request, 'delivery/admin.html')


def show_job(request):
    jobs = JobNotification.objects.all()
    return render(request, 'delivery/show_job.html', {'jobList': jobs})


def open_update_job(request, job_id):
    job = get_object_or_404(JobNotification, id=job_id)
    return render(request, 'delivery/update_job.html', {'job': job})


def update_job(request, job_id):
    job = get_object_or_404(JobNotification, id=job_id)
    if request.method == 'POST':
        job.job_title = request.POST.get('job_title')
        job.company_name = request.POST.get('company_name')
        job.job_description = request.POST.get('job_description')
        job.job_role = request.POST.get('job_role')
        job.required_skills = request.POST.get('required_skills')
        job.experience_required = request.POST.get('experience_required')
        job.job_location = request.POST.get('job_location')
        job.employment_type = request.POST.get('employment_type')
        job.salary_package = request.POST.get('salary_package')
        job.number_of_openings = request.POST.get('number_of_openings') or 1
        deadline = request.POST.get('application_deadline')
        job.application_deadline = deadline if deadline else None
        job.job_status = request.POST.get('job_status')
        job.apply_link = request.POST.get('apply_link') or ''
        company_logo = request.POST.get('company_logo')
        if company_logo:
            job.company_logo = company_logo

        job.save()
        return redirect('show_job')
    return render(request, 'delivery/update_job.html', {'job': job})


def delete_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    if request.method == 'POST':
        job.delete()
        return redirect('show_job')
    return redirect('show_job')


def manage_job(request, job_id):
    selected_job = get_object_or_404(Job, id=job_id)
    all_jobs = Job.objects.filter(company_name=selected_job.company_name).order_by('-id')

    search = request.GET.get('search', '')
    if search:
        all_jobs = all_jobs.filter(job_title__icontains=search)

    location = request.GET.get('location', '')
    if location:
        all_jobs = all_jobs.filter(job_location__icontains=location)

    employment = request.GET.get('employment', '')
    if employment:
        all_jobs = all_jobs.filter(employment_type__iexact=employment)

    experience = request.GET.get('experience', '')
    if experience:
        all_jobs = all_jobs.filter(experience_required__icontains=experience)

    status = request.GET.get('status', '')
    if status:
        all_jobs = all_jobs.filter(job_status__iexact=status)

    company_all_jobs = Job.objects.filter(company_name=selected_job.company_name)
    total_jobs = company_all_jobs.count()
    active_jobs = company_all_jobs.filter(job_status__iexact='Active').count()
    inactive_jobs = company_all_jobs.filter(job_status__iexact='Closed').count()

    today = timezone.localdate()
    expiring_jobs = []
    for j in company_all_jobs:
        if j.application_deadline:
            deadline = j.application_deadline
            if hasattr(deadline, 'date'):
                deadline = deadline.date()
            days_left = (deadline - today).days
            if 0 <= days_left <= 3 and (j.job_status or '').lower() == 'active':
                expiring_jobs.append({
                    'job': j,
                    'days_left': days_left
                })

    context = {
        'company_name': selected_job.company_name,
        'jobs': all_jobs,
        'total_jobs': total_jobs,
        'active_jobs': active_jobs,
        'inactive_jobs': inactive_jobs,
        'expiring_jobs': expiring_jobs,
        'search': search,
        'location': location,
        'employment': employment,
        'experience': experience,
        'status': status,
    }
    return render(request, 'delivery/manage_job.html', context)