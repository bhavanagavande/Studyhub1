from .models import Notification


def notifications_processor(request):
    """Makes unread notification count and latest notifications available
    on every template (used by the navbar bell icon)."""
    if request.user.is_authenticated:
        qs = Notification.objects.filter(user=request.user)
        return {
            'nav_unread_notifications': qs.filter(is_read=False).count(),
            'nav_recent_notifications': qs[:5],
        }
    return {'nav_unread_notifications': 0, 'nav_recent_notifications': []}
