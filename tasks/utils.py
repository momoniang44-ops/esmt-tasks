from django.utils import timezone
from .models import Task

def calculate_prime(user):
    if user.role != 'professeur':
        return 0

    all_tasks = Task.objects.filter(assigned_to=user)
    total = all_tasks.count()

    if total == 0:
        return 0

    done_on_time = all_tasks.filter(status='done', completed_on_time=True).count()
    ratio = done_on_time / total

    if ratio >= 1.0:
        return 100000
    elif ratio >= 0.9:
        return 30000
    else:
        return 0

def get_quarterly_stats(user, year=None):
    if year is None:
        year = timezone.now().year

    stats = []
    for q in range(1, 5):
        start_month = (q - 1) * 3 + 1
        end_month = q * 3
        tasks = Task.objects.filter(
            assigned_to=user,
            created_at__year=year,
            created_at__month__gte=start_month,
            created_at__month__lte=end_month
        )
        total = tasks.count()
        done_on_time = tasks.filter(status='done', completed_on_time=True).count()
        stats.append({
            'quarter': f'T{q} {year}',
            'total': total,
            'done': tasks.filter(status='done').count(),
            'on_time': done_on_time,
            'ratio': round((done_on_time / total * 100) if total > 0 else 0, 1)
        })
    return stats