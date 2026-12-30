from django.contrib import admin

from .models import Bookmark, LearningScheduleItem, LessonNote


admin.site.register(LessonNote)
admin.site.register(Bookmark)
admin.site.register(LearningScheduleItem)
