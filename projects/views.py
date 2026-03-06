from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from .models import Project
from .serializers import ProjectSerializer

User = get_user_model()

class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        return (Project.objects.filter(members=user) |
                Project.objects.filter(creator=user)).distinct()

    def perform_create(self, serializer):
        project = serializer.save(creator=self.request.user)
        project.members.add(self.request.user)

    @action(detail=True, methods=['post'])
    def add_member(self, request, pk=None):
        project = self.get_object()
        if project.creator != request.user:
            return Response({'error': 'Permission refusée'}, status=403)
        user_id = request.data.get('user_id')
        try:
            user = User.objects.get(id=user_id)
            project.members.add(user)
            return Response({'message': 'Membre ajouté'})
        except User.DoesNotExist:
            return Response({'error': 'Utilisateur introuvable'}, status=404)

    @action(detail=True, methods=['delete'])
    def remove_member(self, request, pk=None):
        project = self.get_object()
        if project.creator != request.user:
            return Response({'error': 'Permission refusée'}, status=403)
        user_id = request.data.get('user_id')
        try:
            user = User.objects.get(id=user_id)
            project.members.remove(user)
            return Response({'message': 'Membre retiré'})
        except User.DoesNotExist:
            return Response({'error': 'Utilisateur introuvable'}, status=404)