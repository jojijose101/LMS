from rest_framework import serializers
from .models import User, StudentProfile, TrainerProfile


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id',
            'email',
            'full_name',
            'phone',
            'role',
            'is_active',
            'is_blocked',
            'created_at',
            'updated_at',
        ]


class StudentProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = StudentProfile
        fields = ['id', 'user', 'student_code', 'notes']


class TrainerProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = TrainerProfile
        fields = ['id', 'user', 'expertise', 'bio']

class AdminCreateUserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = [
            'id',
            'email',
            'full_name',
            'phone',
            'role',
            'password',
            'is_active',
            'is_blocked',
        ]

    def validate_role(self, value):
        allowed_roles = ['student', 'trainer', 'admin']
        if value not in allowed_roles:
            raise serializers.ValidationError("Role must be student, trainer, or admin.")
        return value

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User.objects.create_user(password=password, **validated_data)

        if user.role == 'student':
            StudentProfile.objects.create(user=user)

        elif user.role == 'trainer':
            TrainerProfile.objects.create(user=user)

        return user