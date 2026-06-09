from django.db import models
from django.contrib.auth.models import User


class Board(models.Model):
    BOARD_TYPE = [
        ('notice', '공지사항'),
        ('data', '학습자료'),
    ]
    board_type = models.CharField(max_length=10, choices=BOARD_TYPE)
    title      = models.CharField(max_length=200)
    content    = models.TextField()
    author     = models.ForeignKey(User, on_delete=models.CASCADE)
    file       = models.FileField(upload_to='files/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_notice  = models.BooleanField(default=False)
    views      = models.IntegerField(default=0)

    class Meta:
        ordering = ['-is_notice', '-created_at']

    def __str__(self):
        return f'[{self.get_board_type_display()}] {self.title}'


class Comment(models.Model):
    post       = models.ForeignKey(Board, on_delete=models.CASCADE, related_name='comments')
    author     = models.ForeignKey(User, on_delete=models.CASCADE)
    content    = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.author.username}: {self.content[:20]}'
