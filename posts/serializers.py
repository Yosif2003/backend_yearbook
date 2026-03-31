from rest_framework import serializers
from .models import Post

IMAGE_TYPES = {'image/jpeg', 'image/png', 'image/gif', 'image/webp'}
VIDEO_TYPES = {'video/mp4', 'video/webm', 'video/ogg', 'video/quicktime'}


class PostSerializer(serializers.ModelSerializer):
    media_url = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            'id', 'author', 'description',
            'media_file', 'media_url', 'media_type', 'created_at'
        ]
        read_only_fields = ['id', 'created_at', 'media_type', 'media_url']
        extra_kwargs = {
            'media_file': {'write_only': True}
        }

    def get_media_url(self, obj):
        request = self.context.get('request')
        if obj.media_file and request:
            return request.build_absolute_uri(obj.media_file.url)
        return None

    def validate_media_file(self, file):
        content_type = getattr(file, 'content_type', '')
        if content_type in IMAGE_TYPES:
            self._media_type = 'image'
        elif content_type in VIDEO_TYPES:
            self._media_type = 'video'
        else:
            raise serializers.ValidationError(
                "Solo se aceptan imágenes (JPEG, PNG, GIF, WebP) o videos (MP4, WebM, OGG, MOV)."
            )
        return file

    def create(self, validated_data):
        validated_data['media_type'] = getattr(self, '_media_type', 'image')
        return super().create(validated_data)


class PostRecapSerializer(serializers.ModelSerializer):
    """Serializer ligero para la recopilación anual"""
    media_url = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = ['id', 'author', 'description', 'media_url', 'media_type', 'created_at']

    def get_media_url(self, obj):
        request = self.context.get('request')
        if obj.media_file and request:
            return request.build_absolute_uri(obj.media_file.url)
        return None