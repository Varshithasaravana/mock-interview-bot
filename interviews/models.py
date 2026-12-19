from django.db import models

# Create your models here.
from django.contrib.auth.models import User
class InterviewSession(models.Model):
    ROLE_CHOICES=[
        ('python','Python Developer'),
        ('sql','SQL'),
        ('django','Django'),
        ('hr','HR Round'),
    ]
    DIFFICULTY_CHOICES=[
        ('easy','Easy'),
        ('medium','Medium'),
        ('hard','Hard'),
    ]
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='sessions')
    role=models.CharField(max_length=20,choices=ROLE_CHOICES)
    difficulty=models.CharField(max_length=10,choices=DIFFICULTY_CHOICES)
    total_score=models.FloatField(null=True,blank=True)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.user.username}-{self.role}({self.created_at:%d %b %Y})"


class Question(models.Model):
    session=models.ForeignKey(InterviewSession,on_delete=models.CASCADE,related_name='questions')
    question_text=models.TextField()
    order_no=models.PositiveSmallIntegerField()

    class Meta:
        ordering=['order_no']

    def __str__(self):
        return f"Q{self.order_no}:{self.question_text[:50]}"

class Answer(models.Model):
    question=models.OneToOneField(Question,on_delete=models.CASCADE,related_name='answer')
    user_answer=models.TextField()
    score=models.PositiveSmallIntegerField(null=True,blank=True)
    feedback=models.TextField(blank=True)
    model_answer=models.TextField(blank=True)
    def __str__(self):
        return f"Answer to Q{self.question.order_no}"
    