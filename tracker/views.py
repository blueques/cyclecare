import csv
import json
from functools import wraps
from datetime import date
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.utils.html import escape
from django.views.decorators.http import require_GET, require_POST

from .analytics import compute_cycle_prediction, generate_user_insights
from .models import CycleProfile, PeriodLog, SymptomLog


def api_login_required(view):
    @wraps(view)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"error": "Authentication required."}, status=401)
        return view(request, *args, **kwargs)

    return wrapped


def index(request):
    return render(request, "tracker/index.html", {"active_page": "tracker"})


def endometriosis(request):
    return render(request, "tracker/endometriosis.html", {"active_page": "endometriosis"})


def nutrition(request):
    return render(request, "tracker/nutrition.html", {"active_page": "nutrition"})


@require_POST
def api_register(request):
    data = json.loads(request.body or "{}")
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    baseline_cycle = int(data.get("baselineCycleLength") or 28)
    baseline_period = int(data.get("baselinePeriodLength") or 5)

    if len(name) < 2 or "@" not in email or len(password) < 8:
        return JsonResponse({"error": "Valid name, email, and 8+ character password required."}, status=400)
    if User.objects.filter(username=email).exists():
        return JsonResponse({"error": "An account with this email already exists."}, status=409)

    user = User.objects.create_user(username=email, email=email, password=password, first_name=name)
    CycleProfile.objects.create(
        user=user,
        baseline_cycle_length=max(18, min(60, baseline_cycle)),
        baseline_period_length=max(1, min(14, baseline_period)),
    )
    login(request, user)
    return JsonResponse({"ok": True, "name": user.first_name}, status=201)


@require_POST
def api_login(request):
    data = json.loads(request.body or "{}")
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    user = authenticate(request, username=email, password=password)
    if not user:
        return JsonResponse({"error": "Invalid email or password."}, status=401)
    login(request, user)
    return JsonResponse({"ok": True, "name": user.first_name or user.username})


@require_POST
def api_logout(request):
    logout(request)
    return JsonResponse({"ok": True})


@api_login_required
@require_GET
def api_dashboard(request):
    return dashboard_response(request)


def dashboard_response(request):
    profile, _ = CycleProfile.objects.get_or_create(user=request.user)
    periods = list(PeriodLog.objects.filter(user=request.user).order_by("start_date"))
    symptoms = list(SymptomLog.objects.filter(user=request.user).order_by("-log_date"))
    prediction = compute_cycle_prediction(
        periods, profile.baseline_cycle_length, profile.baseline_period_length
    )
    insights = generate_user_insights(periods, symptoms, prediction)
    return JsonResponse({
        "user": {"name": request.user.first_name or request.user.username, "email": request.user.email},
        "prediction": prediction,
        "insights": insights,
        "periods": [
            {
                "id": p.id,
                "startDate": p.start_date.isoformat(),
                "endDate": p.end_date.isoformat() if p.end_date else None,
                "flowIntensity": p.flow_intensity,
                "notes": p.notes,
            }
            for p in periods
        ],
        "symptoms": [
            {
                "id": s.id,
                "logDate": s.log_date.isoformat(),
                "flowLevel": s.flow_level,
                "painLevel": s.pain_level,
                "energyLevel": s.energy_level,
                "mood": s.mood,
                "symptoms": s.symptoms_json,
                "notes": s.notes,
            }
            for s in symptoms
        ],
    })


@api_login_required
@require_POST
def api_add_period(request):
    data = json.loads(request.body or "{}")
    start_str = data.get("startDate")
    end_str = data.get("endDate") or None
    if not start_str:
        return JsonResponse({"error": "startDate is required."}, status=400)
    start_dt = date.fromisoformat(start_str)
    end_dt = date.fromisoformat(end_str) if end_str else None
    if end_dt and end_dt < start_dt:
        return JsonResponse({"error": "endDate cannot precede startDate."}, status=400)

    PeriodLog.objects.create(
        user=request.user,
        start_date=start_dt,
        end_date=end_dt,
        flow_intensity=data.get("flowIntensity", "medium"),
        notes=str(data.get("notes", ""))[:400],
    )
    return dashboard_response(request)


@api_login_required
@require_POST
def api_add_symptom(request):
    data = json.loads(request.body or "{}")
    log_str = data.get("logDate")
    if not log_str:
        return JsonResponse({"error": "logDate is required."}, status=400)

    SymptomLog.objects.create(
        user=request.user,
        log_date=date.fromisoformat(log_str),
        flow_level=data.get("flowLevel", "none"),
        pain_level=max(1, min(5, int(data.get("painLevel", 1)))),
        energy_level=max(1, min(5, int(data.get("energyLevel", 3)))),
        mood=str(data.get("mood", "Calm"))[:40],
        symptoms_json=list(data.get("symptoms", []))[:15],
        notes=str(data.get("notes", ""))[:500],
    )
    return dashboard_response(request)


@api_login_required
@require_GET
def api_download_report(request):
    fmt = request.GET.get("format", "csv")
    periods = PeriodLog.objects.filter(user=request.user).order_by("start_date")
    symptoms = SymptomLog.objects.filter(user=request.user).order_by("log_date")

    if fmt == "html":
        profile, _ = CycleProfile.objects.get_or_create(user=request.user)
        prediction = compute_cycle_prediction(
            list(periods), profile.baseline_cycle_length, profile.baseline_period_length
        )
        rows = "".join(
            f"<tr><td>{escape(s.log_date.isoformat())}</td><td>{s.pain_level}/5</td>"
            f"<td>{s.energy_level}/5</td><td>{escape(s.mood)}</td>"
            f"<td>{escape(', '.join(s.symptoms_json))}</td></tr>"
            for s in symptoms
        )
        html = (
            f"<!doctype html><html><head><meta charset='utf-8'><title>CycleCare Report</title></head>"
            f"<body><h1>CycleCare Monthly Wellness Report — {escape(request.user.first_name or request.user.username)}</h1>"
            f"<p>Avg Cycle: {prediction['average_cycle_length']} days | Next Predicted Start: {escape(str(prediction['predicted_next_start'] or '—'))}</p>"
            f"<table border='1' cellpadding='6'><tr><th>Date</th><th>Pain</th><th>Energy</th><th>Mood</th><th>Symptoms</th></tr>{rows}</table>"
            f"</body></html>"
        )
        resp = HttpResponse(html, content_type="text/html; charset=utf-8")
        resp["Content-Disposition"] = 'attachment; filename="cyclecare-report.html"'
        return resp

    resp = HttpResponse(content_type="text/csv; charset=utf-8")
    resp["Content-Disposition"] = 'attachment; filename="cyclecare-export.csv"'
    writer = csv.writer(resp)
    writer.writerow(["type", "date_start", "date_end", "flow", "pain", "energy", "mood", "symptoms", "notes"])
    for p in periods:
        writer.writerow(["period", p.start_date.isoformat(), p.end_date.isoformat() if p.end_date else "", p.flow_intensity, "", "", "", "", p.notes])
    for s in symptoms:
        writer.writerow(["symptom", s.log_date.isoformat(), "", s.flow_level, s.pain_level, s.energy_level, s.mood, "; ".join(s.symptoms_json), s.notes])
    return resp
