from django.contrib import admin
from .models import Poll, Choice, UserVote

admin.site.register(Poll)
admin.site.register(Choice)
admin.site.register(UserVote)