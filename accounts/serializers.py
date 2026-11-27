from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'role', 'is_active', 'date_joined']
        read_only_fields = ['id', 'username', 'date_joined']


class CreateUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['id', 'username', 'password', 'role', 'is_active']
        read_only_fields = ['id']

    def create(self, validated_data):
        username = validated_data.get('username')
        password = validated_data.get('password')
        role = validated_data.get('role', User.ROLE_TECHNICIAN)
        is_active = validated_data.get('is_active', True)

        user = User(
            username=username,
            role=role,
            is_active=is_active,
        )
        user.set_password(password)
        user.save()
        return user
