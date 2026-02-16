from django.http import HttpResponse
import razorpay
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Course
from .serializers import CourseSerializer

def home(request):
    return HttpResponse("Learning System Running ✅")

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .models import Course, Enrollment
from .forms import RegisterForm, FeedbackForm


def home(request):
    courses = Course.objects.all()
    return render(request, "course_list.html", {"courses": courses})


def register(request):
    form = RegisterForm(request.POST or None)
    if form.is_valid():
        user = form.save(commit=False)
        user.set_password(form.cleaned_data["password"])
        user.save()
        return redirect("login")
    return render(request, "register.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        user = authenticate(
            username=request.POST["username"],
            password=request.POST["password"]
        )
        if user:
            login(request, user)
            return redirect("home")
    return render(request, "login.html")


@login_required
def dashboard(request):
    enrollments = Enrollment.objects.filter(user=request.user)
    return render(request, "dashboard.html", {"enrollments": enrollments})


@login_required
def enroll(request, id):
    course = get_object_or_404(Course, id=id)

    Enrollment.objects.get_or_create(
        user=request.user,
        course=course,
        payment_status="Paid" if not course.is_paid else "Pending"
    )

    return redirect("dashboard")


@login_required
def add_feedback(request, id):
    form = FeedbackForm(request.POST or None)

    if form.is_valid():
        fb = form.save(commit=False)
        fb.user = request.user
        fb.course_id = id
        fb.save()
        return redirect("dashboard")

    return render(request, "feedback.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("login")


import json
from django.http import JsonResponse

@login_required
def save_progress(request, id):
    data = json.loads(request.body)

    enrollment = Enrollment.objects.get(id=id)
    enrollment.watched_seconds = data["time"]

    percent = (data["time"] / data["duration"]) * 100
    enrollment.progress = int(percent)
    enrollment.save()

    return JsonResponse({"status":"saved"})

@login_required
def create_payment(request, id):
    course = Course.objects.get(id=id)

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY, settings.RAZORPAY_SECRET))

    payment = client.order.create({
        "amount": int(course.price * 100),
        "currency": "INR",
        "payment_capture":1
    })

    return render(request,"payment.html",{
        "order":payment,
        "course":course,
        "order_id": payment["id"], #added
        "key":settings.RAZORPAY_KEY
       
    })

@login_required
def payment_success(request,id):
    course = Course.objects.get(id=id)

    Enrollment.objects.create(
        user=request.user,
        course=course,
        # payment_status="Paid"
        defaults={"payment_status":"Paid"}
    )

    return redirect("dashboard")

@api_view(["GET"])
def api_courses(request):
    courses = Course.objects.all()
    serializer = CourseSerializer(courses, many=True)
    return Response(serializer.data)

