from rest_framework import serializers
from .models import Task
from users.serializers import UserSerializer

class TaskSerializer(serializers.ModelSerializer):
    assigned_to_detail = UserSerializer(source='assigned_to', read_only=True)

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'deadline',
            'status', 'project', 'assigned_to', 'assigned_to_detail',
            'completed_on_time', 'created_at'
        ]