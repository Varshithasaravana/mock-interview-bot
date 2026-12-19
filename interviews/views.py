from django.shortcuts import render, redirect, get_object_or_404
from .forms import SessionForm
from .models import InterviewSession, Question,Answer

# Create your views here.
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import Avg, Count, Max
from django.utils import timezone

from .ai_service import generate_questions, AIServiceError,evaluate_answers
def home(request):
    return render(request,'interviews/home.html')

def singup(request):
    if request.method=='POST':
        form=UserCreationForm(request.POST)
        if form.is_valid():
            user=form.save()
            login(request,user)
            return redirect('dashboard')
    else:
        form=UserCreationForm()
    return render(request,'interviews/signup.html',{'form':form})
@login_required
def dashboard(request):
    if request.method == 'POST':
        form = SessionForm(request.POST)
        if form.is_valid():
            session = form.save(commit=False)
            session.user = request.user
            try:
                questions = generate_questions(
                    session.get_role_display(),
                    session.get_difficulty_display(),
                )
            except AIServiceError:
                messages.error(
                    request,
                    "Could not generate questions right now. Please try again in a minute.",
                )
            else:
                with transaction.atomic():
                    session.save()
                    Question.objects.bulk_create([
                        Question(session=session, question_text=q, order_no=i)
                        for i, q in enumerate(questions, start=1)
                    ])
                return redirect('session_detail', session_id=session.id)
    else:
        form = SessionForm()

    sessions = InterviewSession.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'interviews/dashboard.html', {'form': form, 'sessions': sessions})

@login_required
def session_detail(request, session_id):
    session = get_object_or_404(InterviewSession, id=session_id, user=request.user)
    questions = list(session.questions.select_related('answer'))
    completed = session.total_score is not None

    if request.method == 'POST' and questions and not completed:
        texts = []
        for q in questions:
            text = request.POST.get(f'answer_{q.id}', '').strip()[:2000]
            q.draft = text  # keeps what the user typed if something fails
            texts.append(text)

        if not all(texts):
            messages.error(request, "Please answer every question before submitting.")
        else:
            try:
                results = evaluate_answers(
                    session.get_role_display(),
                    session.get_difficulty_display(),
                    [(q.question_text, t) for q, t in zip(questions, texts)],
                )
            except AIServiceError:
                messages.error(request, "Could not evaluate your answers right now. Please try again in a minute.")
            else:
                with transaction.atomic():
                    Answer.objects.bulk_create([
                        Answer(
                            question=q,
                            user_answer=t,
                            score=r['score'],
                            feedback=r['feedback'],
                            model_answer=r['model_answer'],
                        )
                        for q, t, r in zip(questions, texts, results)
                    ])
                    session.total_score = round(sum(r['score'] for r in results) / len(results), 1)
                    session.save()
                return redirect('session_detail', session_id=session.id)

    return render(request, 'interviews/session_detail.html', {
        'session': session,
        'questions': questions,
        'completed': completed,
    })

@login_required
def progress(request):
    done = InterviewSession.objects.filter(
        user=request.user, total_score__isnull=False
    )

    # One row of summary numbers
    stats = done.aggregate(
        total=Count('id'),
        average=Avg('total_score'),
        best=Max('total_score'),
    )

    # GROUP BY role
    role_names = dict(InterviewSession.ROLE_CHOICES)
    by_role = [
        {
            'role': role_names.get(r['role'], r['role']),
            'avg': round(r['avg'], 1),
            'count': r['count'],
        }
        for r in done.values('role')
                     .annotate(avg=Avg('total_score'), count=Count('id'))
                     .order_by('role')
    ]

    # Data for the line chart, oldest first
    trend = done.order_by('created_at')
    trend_data = {
        'labels': [timezone.localtime(s.created_at).strftime('%d %b %H:%M') for s in trend],
        'scores': [s.total_score for s in trend],
    }

    # The 5 lowest-scored answers, with their session (a JOIN)
    weakest = (
        Answer.objects
        .filter(question__session__user=request.user)
        .select_related('question__session')
        .order_by('score')[:5]
    )

    return render(request, 'interviews/progress.html', {
        'stats': stats,
        'by_role': by_role,
        'trend_data': trend_data,
        'weakest': weakest,
    })