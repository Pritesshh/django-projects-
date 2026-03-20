from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.http import JsonResponse
from .models import Paper, Tag, Category, Note, UserProfile, ContactMessage
from .forms import (
    SignupForm, LoginForm, PaperForm, PaperEditForm,
    NoteForm, ContactForm, ProfileForm
)


# ──── Public Pages ────

def landing_page(request):
    return render(request, 'core/landing.html')


def about_page(request):
    return render(request, 'core/about.html')


def features_page(request):
    return render(request, 'core/features.html')


def contact_page(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            return render(request, 'core/contact_success.html')
    else:
        form = ContactForm()
    return render(request, 'core/contact.html', {'form': form})


# ──── Authentication ────

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = SignupForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            login(request, user)
            messages.success(request, 'Welcome to ScholarVault!')
            return redirect('dashboard')
    else:
        form = SignupForm()
    return render(request, 'auth/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard')
            else:
                messages.error(request, 'Invalid credentials. Please try again.')
    else:
        form = LoginForm()
    return render(request, 'auth/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('landing')


# ──── Dashboard ────

@login_required
def dashboard_view(request):
    user = request.user
    total_papers = Paper.objects.filter(uploaded_by=user).count()
    recent_papers = Paper.objects.filter(uploaded_by=user)[:5]
    tags = Tag.objects.filter(created_by=user).annotate(
        paper_count=Count('papers')
    )[:10]
    categories = Category.objects.filter(created_by=user).annotate(
        paper_count=Count('papers')
    )

    context = {
        'total_papers': total_papers,
        'recent_papers': recent_papers,
        'tags': tags,
        'categories': categories,
        'total_notes': Note.objects.filter(user=user).count(),
        'total_tags': Tag.objects.filter(created_by=user).count(),
    }
    return render(request, 'dashboard/dashboard.html', context)


# ──── Paper Operations ────

@login_required
def upload_paper(request):
    categories = Category.objects.filter(created_by=request.user)
    if request.method == 'POST':
        form = PaperForm(request.POST, request.FILES)
        form.fields['category'].queryset = categories
        if form.is_valid():
            paper = form.save(commit=False)
            paper.uploaded_by = request.user
            paper.save()

            # Handle tags
            tags_input = form.cleaned_data.get('tags_input', '')
            if tags_input:
                tag_names = [t.strip() for t in tags_input.split(',') if t.strip()]
                for tag_name in tag_names:
                    tag, created = Tag.objects.get_or_create(
                        name=tag_name.lower(),
                        defaults={'created_by': request.user}
                    )
                    paper.tags.add(tag)

            messages.success(request, 'Paper uploaded successfully!')
            return redirect('paper_detail', pk=paper.pk)
    else:
        form = PaperForm()
        form.fields['category'].queryset = categories
    return render(request, 'dashboard/upload.html', {'form': form})


@login_required
def paper_library(request):
    papers = Paper.objects.filter(uploaded_by=request.user)
    tags = Tag.objects.filter(created_by=request.user)
    categories = Category.objects.filter(created_by=request.user)

    # Search
    query = request.GET.get('q', '')
    if query:
        papers = papers.filter(
            Q(title__icontains=query) |
            Q(author__icontains=query) |
            Q(abstract__icontains=query)
        )

    # Filter by tag
    tag_filter = request.GET.get('tag', '')
    if tag_filter:
        papers = papers.filter(tags__name=tag_filter)

    # Filter by category
    cat_filter = request.GET.get('category', '')
    if cat_filter:
        papers = papers.filter(category__name=cat_filter)

    # Sort
    sort = request.GET.get('sort', '-created_at')
    if sort in ['title', '-title', 'year', '-year', 'created_at', '-created_at', 'author', '-author']:
        papers = papers.order_by(sort)

    context = {
        'papers': papers,
        'tags': tags,
        'categories': categories,
        'query': query,
        'tag_filter': tag_filter,
        'cat_filter': cat_filter,
        'sort': sort,
    }
    return render(request, 'dashboard/library.html', context)


@login_required
def paper_detail(request, pk):
    paper = get_object_or_404(Paper, pk=pk, uploaded_by=request.user)
    notes = Note.objects.filter(paper=paper, user=request.user)

    if request.method == 'POST':
        note_form = NoteForm(request.POST)
        if note_form.is_valid():
            note = note_form.save(commit=False)
            note.paper = paper
            note.user = request.user
            note.save()
            messages.success(request, 'Note added!')
            return redirect('paper_detail', pk=pk)
    else:
        note_form = NoteForm()

    context = {
        'paper': paper,
        'notes': notes,
        'note_form': note_form,
    }
    return render(request, 'dashboard/paper_detail.html', context)


@login_required
def paper_edit(request, pk):
    paper = get_object_or_404(Paper, pk=pk, uploaded_by=request.user)
    categories = Category.objects.filter(created_by=request.user)

    if request.method == 'POST':
        form = PaperEditForm(request.POST, instance=paper)
        form.fields['category'].queryset = categories
        if form.is_valid():
            paper = form.save()
            # Handle tags
            tags_input = form.cleaned_data.get('tags_input', '')
            if tags_input:
                paper.tags.clear()
                tag_names = [t.strip() for t in tags_input.split(',') if t.strip()]
                for tag_name in tag_names:
                    tag, created = Tag.objects.get_or_create(
                        name=tag_name.lower(),
                        defaults={'created_by': request.user}
                    )
                    paper.tags.add(tag)
            messages.success(request, 'Paper updated!')
            return redirect('paper_detail', pk=pk)
    else:
        initial_tags = ', '.join([t.name for t in paper.tags.all()])
        form = PaperEditForm(instance=paper, initial={'tags_input': initial_tags})
        form.fields['category'].queryset = categories

    return render(request, 'dashboard/paper_edit.html', {'form': form, 'paper': paper})


@login_required
def paper_delete(request, pk):
    paper = get_object_or_404(Paper, pk=pk, uploaded_by=request.user)
    if request.method == 'POST':
        paper.delete()
        messages.success(request, 'Paper deleted.')
        return redirect('library')
    return redirect('paper_detail', pk=pk)


@login_required
def delete_note(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    paper_pk = note.paper.pk
    if request.method == 'POST':
        note.delete()
        messages.success(request, 'Note deleted.')
    return redirect('paper_detail', pk=paper_pk)


# ──── Tags & Categories ────

@login_required
def tags_page(request):
    tags = Tag.objects.filter(created_by=request.user).annotate(
        paper_count=Count('papers')
    )
    categories = Category.objects.filter(created_by=request.user).annotate(
        paper_count=Count('papers')
    )

    # Create new category
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'add_category':
            name = request.POST.get('name', '').strip()
            desc = request.POST.get('description', '').strip()
            if name:
                Category.objects.get_or_create(
                    name=name,
                    defaults={'description': desc, 'created_by': request.user}
                )
                messages.success(request, f'Category "{name}" created!')
        elif action == 'add_tag':
            name = request.POST.get('name', '').strip()
            color = request.POST.get('color', '#6C5CE7')
            if name:
                Tag.objects.get_or_create(
                    name=name.lower(),
                    defaults={'color': color, 'created_by': request.user}
                )
                messages.success(request, f'Tag "{name}" created!')
        return redirect('tags')

    context = {
        'tags': tags,
        'categories': categories,
    }
    return render(request, 'dashboard/tags.html', context)


# ──── Profile ────

@login_required
def profile_view(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    total_papers = Paper.objects.filter(uploaded_by=request.user).count()
    total_notes = Note.objects.filter(user=request.user).count()
    total_tags = Tag.objects.filter(created_by=request.user).count()

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            profile = form.save()
            request.user.first_name = form.cleaned_data.get('first_name', '')
            request.user.last_name = form.cleaned_data.get('last_name', '')
            request.user.email = form.cleaned_data.get('email', request.user.email)
            request.user.save()
            messages.success(request, 'Profile updated!')
            return redirect('profile')
    else:
        form = ProfileForm(
            instance=profile,
            initial={
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
                'email': request.user.email,
            }
        )

    context = {
        'form': form,
        'profile': profile,
        'total_papers': total_papers,
        'total_notes': total_notes,
        'total_tags': total_tags,
    }
    return render(request, 'dashboard/profile.html', context)