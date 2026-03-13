from rest_framework import serializers
from .models import Quiz, QuizQuestion, QuizOption, QuizAttempt, QuizAnswer


class QuizOptionAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizOption
        fields = [
            'id',
            'question',
            'option_text',
            'is_correct',
            'order',
            'created_at',
            'updated_at',
        ]


class QuizQuestionAdminSerializer(serializers.ModelSerializer):
    options = QuizOptionAdminSerializer(many=True, read_only=True)

    class Meta:
        model = QuizQuestion
        fields = [
            'id',
            'quiz',
            'question_text',
            'marks',
            'order',
            'options',
            'created_at',
            'updated_at',
        ]


class QuizAdminSerializer(serializers.ModelSerializer):
    lesson_title = serializers.CharField(source='lesson.title', read_only=True)
    course_title = serializers.CharField(source='lesson.module.course.title', read_only=True)
    questions = QuizQuestionAdminSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = [
            'id',
            'lesson',
            'lesson_title',
            'course_title',
            'title',
            'description',
            'instructions',
            'time_limit_minutes',
            'pass_mark',
            'max_attempts',
            'is_active',
            'questions',
            'created_at',
            'updated_at',
        ]

    def validate_lesson(self, value):
        if value.lesson_type not in ['assignment', 'mixed', 'text', 'pdf', 'video']:
            return value
        return value
    

class QuizAdminSerializer(serializers.ModelSerializer):
    lesson_title = serializers.CharField(source='lesson.title', read_only=True)
    course_title = serializers.CharField(source='lesson.module.course.title', read_only=True)
    questions = QuizQuestionAdminSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = [
            'id',
            'lesson',
            'lesson_title',
            'course_title',
            'title',
            'description',
            'instructions',
            'time_limit_minutes',
            'pass_mark',
            'max_attempts',
            'is_active',
            'questions',
            'created_at',
            'updated_at',
        ]


class QuizOptionStudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizOption
        fields = [
            'id',
            'option_text',
            'order',
        ]


class QuizQuestionStudentSerializer(serializers.ModelSerializer):
    options = QuizOptionStudentSerializer(many=True, read_only=True)

    class Meta:
        model = QuizQuestion
        fields = [
            'id',
            'question_text',
            'marks',
            'order',
            'options',
        ]


class QuizStudentSerializer(serializers.ModelSerializer):
    lesson_title = serializers.CharField(source='lesson.title', read_only=True)
    course_title = serializers.CharField(source='lesson.module.course.title', read_only=True)
    questions = QuizQuestionStudentSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = [
            'id',
            'lesson',
            'lesson_title',
            'course_title',
            'title',
            'description',
            'instructions',
            'time_limit_minutes',
            'pass_mark',
            'max_attempts',
            'is_active',
            'questions',
        ]


class QuizAttemptSerializer(serializers.ModelSerializer):
    quiz_title = serializers.CharField(source='quiz.title', read_only=True)
    student_name = serializers.CharField(source='student.full_name', read_only=True)

    class Meta:
        model = QuizAttempt
        fields = [
            'id',
            'quiz',
            'quiz_title',
            'student',
            'student_name',
            'attempt_number',
            'status',
            'started_at',
            'submitted_at',
            'score',
            'total_marks',
            'percentage',
            'is_passed',
            'created_at',
            'updated_at',
        ]
        read_only_fields = [
            'student',
            'attempt_number',
            'status',
            'started_at',
            'submitted_at',
            'score',
            'total_marks',
            'percentage',
            'is_passed',
        ]


class QuizAnswerSerializer(serializers.ModelSerializer):
    question_text = serializers.CharField(source='question.question_text', read_only=True)
    selected_option_text = serializers.CharField(source='selected_option.option_text', read_only=True)

    class Meta:
        model = QuizAnswer
        fields = [
            'id',
            'attempt',
            'question',
            'question_text',
            'selected_option',
            'selected_option_text',
            'is_correct',
            'marks_awarded',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['is_correct', 'marks_awarded']

class StartQuizAttemptSerializer(serializers.Serializer):
    quiz = serializers.UUIDField()


class SubmitQuizAnswerItemSerializer(serializers.Serializer):
    question = serializers.UUIDField()
    selected_option = serializers.UUIDField(required=False, allow_null=True)


class SubmitQuizAttemptSerializer(serializers.Serializer):
    answers = SubmitQuizAnswerItemSerializer(many=True)
