from django.contrib import admin
from .models import Paper, Tag, Category, Note, UserProfile, ContactMessage


@admin.register(Paper)
class PaperAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'year', 'category', 'uploaded_by', 'created_at')
    list_filter = ('category', 'year', 'created_at')
    search_fields = ('title', 'author', 'abstract')


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('name', 'color', 'created_by')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'created_by')


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('paper', 'user', 'created_at')


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'institution')


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'is_read', 'created_at')
    list_filter = ('is_read',)
