from django.contrib import admin
from .models import Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ['author', 'media_type', 'description_short', 'created_at']
    list_filter = ['media_type', 'created_at']
    search_fields = ['author', 'description']
    readonly_fields = ['created_at', 'media_type']

    def description_short(self, obj):
        return obj.description[:60] + '...' if len(obj.description) > 60 else obj.description
    description_short.short_description = 'Descripción'