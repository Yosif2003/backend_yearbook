from django.db import models


def upload_to_media(instance, filename):
    """Organiza uploads por año/mes"""
    from datetime import date
    today = date.today()
    return f"uploads/{today.year}/{today.month:02d}/{filename}"


class Post(models.Model):
    MEDIA_TYPE_CHOICES = [
        ('image', 'Imagen'),
        ('video', 'Video'),
    ]

    author = models.CharField(max_length=150, verbose_name="Publicado por")
    description = models.TextField(blank=True, verbose_name="Descripción")
    media_file = models.FileField(upload_to=upload_to_media, verbose_name="Archivo")
    media_type = models.CharField(
        max_length=10,
        choices=MEDIA_TYPE_CHOICES,
        verbose_name="Tipo de medio"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Publicación"
        verbose_name_plural = "Publicaciones"

    def __str__(self):
        return f"{self.author} — {self.created_at.strftime('%d/%m/%Y')}"