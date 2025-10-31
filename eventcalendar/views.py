from django.views.generic import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import render

from calendarapp.models import Event
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import JsonResponse, HttpResponseBadRequest
from django.core.mail import send_mail, BadHeaderError
import traceback
from django.db.models import Case, When, IntegerField


class DashboardView(LoginRequiredMixin, View):
    login_url = "accounts:signin"
    template_name = "calendarapp/dashboard.html"

    def get(self, request, *args, **kwargs):
        events = Event.objects.get_all_events(user=request.user)
        running_events = Event.objects.get_running_events(user=request.user)
        # order latest events by importance (high -> normal -> low) then start_time
        importance_case = Case(
            When(importance="high", then=1),
            When(importance="normal", then=2),
            When(importance="low", then=3),
            default=2,
            output_field=IntegerField(),
        )
        latest_events = (
            Event.objects.filter(user=request.user, is_active=True, is_deleted=False)
            .annotate(importance_rank=importance_case)
            .order_by("importance_rank", "start_time")[:10]
        )
        completed_events = Event.objects.get_completed_events(user=request.user)
        upcoming_events = Event.objects.get_upcoming_events(user=request.user)
        # detect conflicts across all active events for this user
        has_conflicts = any(e.has_conflict for e in events)
        conflicting_events = [e for e in events if e.has_conflict]
        context = {
            "total_event": events.count(),
            "running_events": running_events,
            "latest_events": latest_events,
            "completed_events": completed_events.count(),
            "upcoming_events": upcoming_events,
            "has_conflicts": has_conflicts,
            "conflicting_events": conflicting_events,
        }
        return render(request, self.template_name, context)


@login_required
@require_POST
def send_notify_email(request):
    """Send notification emails to the configured distribution list.

    This endpoint expects POST and is protected by login. It returns JSON with
    success status and message. The recipients list is taken from
    settings.NOTIFY_EMAIL_LIST. The subject/body are simple and can be
    customized or extended to include context about the 'update'.
    """
    recipients = getattr(settings, 'NOTIFY_EMAIL_LIST', []) or []
    if not recipients:
        return JsonResponse({'success': False, 'message': 'No recipients configured.'}, status=400)

    subject = request.POST.get('subject') or 'Event Calendar: Update Notification'
    message = request.POST.get('message') or 'This is an automated notification from Event Calendar.'
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', settings.EMAIL_HOST_USER)

    try:
        send_mail(subject, message, from_email, recipients, fail_silently=False)
        return JsonResponse({'success': True, 'message': f'Email sent to {len(recipients)} recipient(s).'})
    except Exception as e:
        # return the error message (useful for debugging in dev). In production consider logging only.
        tb = traceback.format_exc()
        return JsonResponse({'success': False, 'message': str(e), 'trace': tb}, status=500)
