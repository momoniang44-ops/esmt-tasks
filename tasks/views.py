from rest_framework import viewsets, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from django.db.models import Q
from django.utils import timezone
from .models import Task
from .serializers import TaskSerializer
from .utils import calculate_prime

class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Task.objects.filter(
            Q(project__creator=user) | Q(project__members=user)
        ).distinct()
        status_filter = self.request.query_params.get('status')
        assigned_filter = self.request.query_params.get('assigned_to')
        project_filter = self.request.query_params.get('project')
        if status_filter:
            qs = qs.filter(status=status_filter)
        if assigned_filter:
            qs = qs.filter(assigned_to=assigned_filter)
        if project_filter:
            qs = qs.filter(project=project_filter)
        return qs

    def perform_create(self, serializer):
        user = self.request.user
        assigned = serializer.validated_data.get('assigned_to')
        if user.role == 'etudiant' and assigned and assigned.role == 'professeur':
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Un étudiant ne peut pas assigner un professeur.")
        serializer.save()

    def update(self, request, *args, **kwargs):
        task = self.get_object()
        user = request.user
        if task.project.creator != user and task.assigned_to != user:
            return Response({'error': 'Permission refusée'}, status=403)
        return super().update(request, *args, **kwargs)

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def user_stats(request):
    user = request.user
    all_tasks = Task.objects.filter(assigned_to=user)
    done_tasks = all_tasks.filter(status='done')
    on_time_tasks = done_tasks.filter(completed_on_time=True)

    total = all_tasks.count()
    done = done_tasks.count()
    on_time = on_time_tasks.count()
    ratio = (on_time / total * 100) if total > 0 else 0

    current_year = timezone.now().year
    quarters = []
    for q in range(1, 5):
        start_month = (q - 1) * 3 + 1
        end_month = q * 3
        q_tasks = all_tasks.filter(
            created_at__year=current_year,
            created_at__month__gte=start_month,
            created_at__month__lte=end_month
        )
        quarters.append({
            'quarter': f'T{q}',
            'total': q_tasks.count(),
            'done': q_tasks.filter(status='done').count(),
            'on_time': q_tasks.filter(status='done', completed_on_time=True).count(),
        })

    return Response({
        'total_tasks': total,
        'done_tasks': done,
        'on_time_tasks': on_time,
        'completion_ratio': round(ratio, 2),
        'prime_eligible': calculate_prime(user),
        'quarters': quarters,
    })