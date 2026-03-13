from django.contrib import admin
from .models import CourseAIAgent, AIDocumentSource, AIConversation, AIMessage

admin.site.register(CourseAIAgent)
admin.site.register(AIDocumentSource)
admin.site.register(AIConversation)
admin.site.register(AIMessage)