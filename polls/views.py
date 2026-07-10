from rest_framework import generics, permissions, filters, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404
from .models import Poll, Choice, UserVote
from .serializers import PollSerializer, ChoiceSerializer
from django.db import transaction, IntegrityError
from django.db.models import F


class PollListCreate(generics.ListCreateAPIView):
    queryset = Poll.objects.all()
    serializer_class = PollSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [filters.SearchFilter]
    search_fields = ['title']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class PollDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Poll.objects.all()
    serializer_class = PollSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def perform_destroy(self, instance):
        if instance.created_by != self.request.user:
            raise PermissionDenied("Non hai i permessi per cancellare questo sondaggio.")
        instance.delete()

    def perform_update(self, serializer):
        if serializer.instance.created_by != self.request.user:
            raise PermissionDenied("Non hai i permessi per modificare questo sondaggio.")
        serializer.save()


class ChoiceCreateView(generics.CreateAPIView):
    serializer_class = ChoiceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        poll_id = self.kwargs.get('poll_id')
        poll = get_object_or_404(Poll, pk=poll_id)
        if poll.created_by != self.request.user:
            raise PermissionDenied("Solo l'autore del sondaggio può aggiungere opzioni.")
        serializer.save(poll=poll)


class PollResultsView(generics.RetrieveAPIView):
    queryset = Poll.objects.all()
    serializer_class = PollSerializer
    permission_classes = [permissions.AllowAny]

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        data = serializer.data
        total_votes = sum(choice.get('votes', 0) for choice in data.get('choices', []))
        for choice in data.get('choices', []):
            choice['percentage'] = round((choice['votes'] / total_votes) * 100, 2) if total_votes > 0 else 0
        return Response(data)


class VoteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, poll_id, choice_id):
        poll = get_object_or_404(Poll, pk=poll_id)

        if not poll.is_active:
            return Response({"error": "Questo sondaggio è chiuso."}, status=status.HTTP_400_BAD_REQUEST)

        choice = get_object_or_404(Choice, pk=choice_id, poll=poll)

        try:
            with transaction.atomic():
                UserVote.objects.create(user=request.user, poll=poll)
                Choice.objects.filter(pk=choice.pk).update(votes=F('votes') + 1)
        except IntegrityError:
            return Response({"error": "Hai già votato in questo sondaggio."}, status=status.HTTP_403_FORBIDDEN)

        return Response({"message": "Voto registrato con successo!"}, status=status.HTTP_200_OK)