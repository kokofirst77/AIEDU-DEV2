from django.contrib import admin
from .models import Board, Comment


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    readonly_fields = ('author', 'content', 'created_at')


@admin.register(Board)
class BoardAdmin(admin.ModelAdmin):
    list_display  = ('title', 'board_type', 'author', 'is_notice', 'views', 'created_at')
    list_filter   = ('board_type', 'is_notice', 'created_at')
    search_fields = ('title', 'content', 'author__username')
    readonly_fields = ('views', 'created_at', 'updated_at')
    inlines = [CommentInline]


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display  = ('post', 'author', 'content', 'created_at')
    list_filter   = ('created_at',)
    search_fields = ('content', 'author__username')
    readonly_fields = ('created_at',)
