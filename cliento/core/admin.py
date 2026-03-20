from django.contrib import admin
from .models import Client, Project, Task, ProjectFile, Payment, Message, UserProfile

admin.site.register(Client)
admin.site.register(Project)
admin.site.register(Task)
admin.site.register(ProjectFile)
admin.site.register(Payment)
admin.site.register(Message)
admin.site.register(UserProfile)