from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count
from datetime import datetime

from .models import Post
from .serializers import PostSerializer, PostRecapSerializer


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    http_method_names = ['get', 'post', 'delete', 'head', 'options']

    def get_serializer_context(self):
        return {'request': self.request}

    @action(detail=False, methods=['get'], url_path='recap/(?P<year>[0-9]{4})')
    def recap(self, request, year=None):
        """
        GET /api/posts/recap/{year}/
        Devuelve todas las publicaciones del año especificado,
        agrupadas por mes, con estadísticas.
        """
        try:
            year = int(year)
        except (ValueError, TypeError):
            return Response({'error': 'Año inválido.'}, status=status.HTTP_400_BAD_REQUEST)

        posts = Post.objects.filter(created_at__year=year).order_by('created_at')

        if not posts.exists():
            return Response(
                {'error': f'No hay publicaciones para el año {year}.'},
                status=status.HTTP_404_NOT_FOUND
            )

        # Agrupar por mes
        months_data = {}
        month_names = [
            '', 'Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
            'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'
        ]

        for post in posts:
            month_num = post.created_at.month
            month_key = str(month_num)
            if month_key not in months_data:
                months_data[month_key] = {
                    'month': month_num,
                    'month_name': month_names[month_num],
                    'posts': []
                }
            serializer = PostRecapSerializer(post, context={'request': request})
            months_data[month_key]['posts'].append(serializer.data)

        # Estadísticas globales del año
        total = posts.count()
        images = posts.filter(media_type='image').count()
        videos = posts.filter(media_type='video').count()
        authors = list(posts.values_list('author', flat=True).distinct())

        return Response({
            'year': year,
            'stats': {
                'total_posts': total,
                'images': images,
                'videos': videos,
                'contributors': authors,
                'total_contributors': len(authors),
            },
            'months': list(months_data.values()),
        })

    @action(detail=False, methods=['get'], url_path='years')
    def available_years(self, request):
        """GET /api/posts/years/ — lista de años con publicaciones"""
        years = (
            Post.objects.dates('created_at', 'year')
            .values_list('created_at__year', flat=True)
            .distinct()
            .order_by('-created_at__year')
        )
        return Response({'years': list(years)})