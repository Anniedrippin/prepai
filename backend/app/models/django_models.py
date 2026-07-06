# from django.db import models
# from django.contrib.auth.hashers import make_password

# class User(models.Model):
#     email = models.EmailField(unique=True, db_index=True)
#     full_name = models.CharField(max_length=255)
#     hashed_password = models.CharField(max_length=255)
#     is_active = models.BooleanField(default=True)
#     created_at= models.DateTimeField(auto_now_add=True)
#     updated_at= models.DateTimeField(auto_now=True)

#     class Meta:
#         app_label = "django_models"
#         db_table= "users"
    
#     def __str__(self):
#         return self.email
    
# class InterviewSession(models.Model):
#     STATUS_CHOICES = [
#         ("pending", "Pending"),
#         ("active", "Active"),
#         ("completed", "Completed"),
#         ("failed", "Failed"),
#     ]

#     user = models.ForeignKey(User, on_delete= models.CASCADE, related_name="sessions")
#     job_title = models.CharField(max_length=255)
#     job_description = models.TextField()
#     tech_stack = models.JSONField(default=list)
#     experience_level = models.CharField(
#         max_length=50,
#         choices=[("junior", "Junior"), ("mid","Mid"), ("senior","Senior")],
#         default="mid",
#     )
#     status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
#     total_questions = models.IntegerField(default=5)
#     completed_at = models.DateTimeField(null=True, blank=True)
#     overall_score = models.FloatField(null=True, blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         app_label = "django_models"
#         db_table = "interview_sessions"
#         ordering = ["-created_at"]

# class Questions(models.Model):
#     CATEGORY_CHOICES = [
#         ("technical", "Technical"),
#         ("behavioral", "Behavioral"),
#         ("system_design", "System Design"),
#         ("coding", "Coding"),
#     ]

#     session = models.ForeignKey(InterviewSession, on_delete=models.CASCADE, related_name="questions")
#     question_text = models.TextField()
#     category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
#     difficulty = models.CharField(
#         max_length=20,
#         choices=[("easy","Easy"), ("medium","Medium"), ("hard","Hard")],
#         )
#     order = models.IntegerField(default=0)
#     rag_context = models.TextField(blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         app_label = "django_models"
#         db_table= "questions"
#         ordering = ["order"]

# class Answers(models.Model):
#     questions = models.OneToOneField(Questions, on_delete=models.CASCADE, related_name="answer")
#     user_answer = models.TextField()
#     ai_feedback = models.TextField(blank=True)
#     score = models.FloatField(null=True, blank=True)
#     strengths = models.JSONField(default=list)
#     improvements = models.JSONField(default=list)
#     sample_answer = models.TextField(blank=True)
#     processing_time_ms = models.IntegerField(null=True, blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         app_label= "django_models"
#         db_table= "answers"

# class KnowledgeDocument(models.Model):
#     title = models.CharField(max_length=500)
#     content = models.TextField()
#     source = models.CharField(max_length=255, blank=True)
#     category = models.CharField(max_length=100)
#     chunk_ids = models.JSONField(default=list)
#     is_indexed = models.BooleanField(default=False)
#     created_at = models.DateTimeField(auto_now_add=True)
    
#     class Meta:
#         app_label = "django_models"
#         db_table = "knowledge_documents"

"""
Django ORM models - these define the database schema.
Run `python manage.py makemigrations && python manage.py migrate` to apply.
"""
from django.db import models
from django.contrib.auth.hashers import make_password


class User(models.Model):
    email = models.EmailField(unique=True, db_index=True)
    full_name = models.CharField(max_length=255)
    hashed_password = models.CharField(max_length=255)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        app_label = "django_models"
        db_table = "users"

    def __str__(self):
        return self.email


class InterviewSession(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("active", "Active"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="sessions")
    job_title = models.CharField(max_length=255)
    job_description = models.TextField()
    tech_stack = models.JSONField(default=list)  # e.g. ["Python", "FastAPI", "React"]
    experience_level = models.CharField(
        max_length=50,
        choices=[("junior", "Junior"), ("mid", "Mid"), ("senior", "Senior")],
        default="mid",
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    total_questions = models.IntegerField(default=5)
    completed_at = models.DateTimeField(null=True, blank=True)
    overall_score = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "django_models"
        db_table = "interview_sessions"
        ordering = ["-created_at"]


class Question(models.Model):
    CATEGORY_CHOICES = [
        ("technical", "Technical"),
        ("behavioral", "Behavioral"),
        ("system_design", "System Design"),
        ("coding", "Coding"),
    ]

    session = models.ForeignKey(
        InterviewSession, on_delete=models.CASCADE, related_name="questions"
    )
    question_text = models.TextField()
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    difficulty = models.CharField(
        max_length=20,
        choices=[("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")],
    )
    order = models.IntegerField(default=0)
    rag_context = models.TextField(blank=True)  # Retrieved context used to generate
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "django_models"
        db_table = "questions"
        ordering = ["order"]


class Answer(models.Model):
    question = models.OneToOneField(
        Question, on_delete=models.CASCADE, related_name="answer", db_column="question_id",
    )
    user_answer = models.TextField()
    ai_feedback = models.TextField(blank=True)
    score = models.FloatField(null=True, blank=True)  # 0.0 - 10.0
    strengths = models.JSONField(default=list)
    improvements = models.JSONField(default=list)
    sample_answer = models.TextField(blank=True)
    processing_time_ms = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "django_models"
        db_table = "answers"


class KnowledgeDocument(models.Model):
    """Documents ingested into the RAG vector store."""

    title = models.CharField(max_length=500)
    content = models.TextField()
    source = models.CharField(max_length=500, blank=True)
    category = models.CharField(max_length=100)  # e.g. "python", "system_design"
    chunk_ids = models.JSONField(default=list)  # ChromaDB chunk IDs
    is_indexed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "django_models"
        db_table = "knowledge_documents"