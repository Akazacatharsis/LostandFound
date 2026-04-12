import json
from datetime import datetime
from functools import wraps

from django.contrib.auth import authenticate, get_user_model, login, logout
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods

from .models import Notice, Response

User = get_user_model()


def _build_image_url(request, image_field):
    if image_field:
        return request.build_absolute_uri(image_field.url)
    return None


def _parse_payload(request):
    if request.content_type and "application/json" in request.content_type:
        try:
            return json.loads(request.body.decode("utf-8") or "{}")
        except json.JSONDecodeError:
            return None
    return request.POST.dict()


def _serialize_user(user, request):
    return {
        "id": user.id,
        "login_id": user.username,
        "nickname": user.nickname,
        "email": user.email,
        "profile_image": _build_image_url(request, user.profile_image),
    }


def _serialize_response(response, request):
    return {
        "id": response.id,
        "message": response.message,
        "created_at": response.created_at.isoformat(),
        "responder": _serialize_user(response.responder, request),
    }


def _serialize_notice(notice, request, user=None, include_responses=False):
    item = {
        "id": notice.id,
        "type": notice.type,
        "date": notice.date.isoformat(),
        "venue": notice.venue,
        "contact": notice.contact,
        "description": notice.description,
        "image": _build_image_url(request, notice.image),
        "status": notice.status,
        "created_at": notice.created_at.isoformat(),
        "updated_at": notice.updated_at.isoformat(),
        "response_count": notice.responses.count(),
        "owner": _serialize_user(notice.owner, request),
        "can_mark_complete": bool(
            user and user.is_authenticated and user.id == notice.owner_id and notice.status == Notice.Status.ACTIVE
        ),
    }
    if include_responses:
        responses = Response.objects.filter(notice=notice).select_related("responder")
        item["responses"] = [_serialize_response(r, request) for r in responses]
    return item


def _auth_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({"detail": "Authentication required."}, status=401)
        return view_func(request, *args, **kwargs)

    return _wrapped


@require_GET
@ensure_csrf_cookie
def csrf_cookie(request):
    return JsonResponse({"detail": "CSRF cookie set."})


@require_http_methods(["POST"])
def register_view(request):
    payload = _parse_payload(request)
    if payload is None:
        return JsonResponse({"detail": "Invalid JSON payload."}, status=400)

    login_id = (payload.get("login_id") or "").strip()
    password = payload.get("password") or ""
    nickname = (payload.get("nickname") or "").strip()
    email = (payload.get("email") or "").strip()
    profile_image = request.FILES.get("profile_image")

    if not all([login_id, password, nickname, email]):
        return JsonResponse({"detail": "login_id, password, nickname, and email are required."}, status=400)
    if User.objects.filter(username=login_id).exists():
        return JsonResponse({"detail": "Login ID already exists."}, status=400)
    if User.objects.filter(email=email).exists():
        return JsonResponse({"detail": "Email already exists."}, status=400)

    user = User.objects.create_user(username=login_id, password=password, nickname=nickname, email=email)
    if profile_image:
        user.profile_image = profile_image
        user.save(update_fields=["profile_image"])

    login(request, user)
    request.session.set_expiry(60 * 60 * 24 * 14)

    return JsonResponse({"detail": "Registered successfully.", "user": _serialize_user(user, request)}, status=201)


@require_http_methods(["POST"])
def login_view(request):
    payload = _parse_payload(request)
    if payload is None:
        return JsonResponse({"detail": "Invalid JSON payload."}, status=400)

    login_id = (payload.get("login_id") or "").strip()
    password = payload.get("password") or ""
    remember = payload.get("remember", True)
    remember = str(remember).lower() not in {"false", "0", "no"}

    user = authenticate(request, username=login_id, password=password)
    if user is None:
        return JsonResponse({"detail": "Invalid login credentials."}, status=400)

    login(request, user)
    request.session.set_expiry(60 * 60 * 24 * 14 if remember else 0)
    return JsonResponse({"detail": "Logged in.", "user": _serialize_user(user, request)})


@require_http_methods(["POST"])
def logout_view(request):
    if request.user.is_authenticated:
        logout(request)

    response = JsonResponse({"detail": "Logged out."})
    response.delete_cookie("sessionid")
    return response


@require_GET
def me_view(request):
    if not request.user.is_authenticated:
        return JsonResponse({"detail": "Not logged in."}, status=401)
    return JsonResponse({"user": _serialize_user(request.user, request)})


@require_http_methods(["GET", "POST"])
def notices_view(request):
    if request.method == "GET":
        notices = Notice.objects.filter(status=Notice.Status.ACTIVE).select_related("owner").prefetch_related("responses")
        return JsonResponse(
            {"notices": [_serialize_notice(notice, request, user=request.user) for notice in notices]}
        )

    if not request.user.is_authenticated:
        return JsonResponse({"detail": "Authentication required."}, status=401)

    payload = _parse_payload(request)
    if payload is None:
        return JsonResponse({"detail": "Invalid JSON payload."}, status=400)

    notice_type = (payload.get("type") or "").strip().lower()
    date_raw = (payload.get("date") or "").strip()
    venue = (payload.get("venue") or "").strip()
    contact = (payload.get("contact") or "").strip()
    description = (payload.get("description") or "").strip()

    if notice_type not in {Notice.Type.LOST, Notice.Type.FOUND}:
        return JsonResponse({"detail": "type must be either 'lost' or 'found'."}, status=400)
    if not all([date_raw, venue, contact, description]):
        return JsonResponse({"detail": "date, venue, contact, and description are required."}, status=400)

    try:
        notice_date = datetime.strptime(date_raw, "%Y-%m-%d").date()
    except ValueError:
        return JsonResponse({"detail": "date must be in YYYY-MM-DD format."}, status=400)

    notice = Notice.objects.create(
        owner=request.user,
        type=notice_type,
        date=notice_date,
        venue=venue,
        contact=contact,
        description=description,
        image=request.FILES.get("image"),
    )
    return JsonResponse({"detail": "Notice created.", "notice": _serialize_notice(notice, request, user=request.user)}, status=201)


@require_GET
def notice_detail_view(request, notice_id):
    notice = get_object_or_404(Notice.objects.select_related("owner").prefetch_related("responses"), pk=notice_id)
    return JsonResponse({"notice": _serialize_notice(notice, request, user=request.user, include_responses=True)})


@require_http_methods(["POST"])
@_auth_required
def respond_view(request, notice_id):
    notice = get_object_or_404(Notice, pk=notice_id)
    if notice.status == Notice.Status.COMPLETED:
        return JsonResponse({"detail": "This notice has been completed."}, status=400)

    payload = _parse_payload(request)
    if payload is None:
        return JsonResponse({"detail": "Invalid JSON payload."}, status=400)
    message = (payload.get("message") or "").strip()
    if not message:
        return JsonResponse({"detail": "message is required."}, status=400)

    response = Response.objects.create(notice=notice, responder=request.user, message=message)

    # Requirement: once a notice is responded, mark it as completed.
    notice.status = Notice.Status.COMPLETED
    notice.save(update_fields=["status", "updated_at"])

    return JsonResponse(
        {
            "detail": "Response submitted. Notice marked as completed.",
            "response": _serialize_response(response, request),
            "notice_status": notice.status,
        },
        status=201,
    )


@require_http_methods(["POST"])
@_auth_required
def mark_complete_view(request, notice_id):
    notice = get_object_or_404(Notice, pk=notice_id)
    if notice.owner_id != request.user.id:
        return JsonResponse({"detail": "Only the notice owner can mark complete."}, status=403)
    if notice.status == Notice.Status.COMPLETED:
        return JsonResponse({"detail": "Notice is already completed.", "notice": _serialize_notice(notice, request, user=request.user)})

    notice.status = Notice.Status.COMPLETED
    notice.save(update_fields=["status", "updated_at"])
    return JsonResponse({"detail": "Notice marked completed.", "notice": _serialize_notice(notice, request, user=request.user)})


@require_GET
@_auth_required
def my_notices_view(request):
    created_notices = (
        Notice.objects.filter(owner=request.user).select_related("owner").prefetch_related("responses")
    )
    responded_notices = (
        Notice.objects.filter(responses__responder=request.user)
        .distinct()
        .select_related("owner")
        .prefetch_related("responses")
    )

    return JsonResponse(
        {
            "created": [_serialize_notice(notice, request, user=request.user) for notice in created_notices],
            "responded": [_serialize_notice(notice, request, user=request.user) for notice in responded_notices],
        }
    )
