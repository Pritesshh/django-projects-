from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Paper, Note, Tag, Category, ContactMessage, UserProfile


class SignupForm(UserCreationForm):
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'class': 'sv-input',
            'placeholder': 'you@university.edu'
        })
    )
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'sv-input',
            'placeholder': 'Choose a username'
        })
    )
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'sv-input',
            'placeholder': 'Create a password'
        })
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'sv-input',
            'placeholder': 'Confirm password'
        })
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')


class LoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'sv-input',
            'placeholder': 'Username or email'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'sv-input',
            'placeholder': 'Your password'
        })
    )


class PaperForm(forms.ModelForm):
    tags_input = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'sv-input',
            'placeholder': 'e.g. machine-learning, NLP, transformer'
        })
    )

    class Meta:
        model = Paper
        fields = ['title', 'author', 'year', 'abstract', 'category', 'pdf_file']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'sv-input',
                'placeholder': 'Full paper title'
            }),
            'author': forms.TextInput(attrs={
                'class': 'sv-input',
                'placeholder': 'Author names'
            }),
            'year': forms.NumberInput(attrs={
                'class': 'sv-input',
                'placeholder': '2024'
            }),
            'abstract': forms.Textarea(attrs={
                'class': 'sv-input sv-textarea',
                'placeholder': 'Paper abstract or summary...',
                'rows': 4
            }),
            'category': forms.Select(attrs={
                'class': 'sv-input'
            }),
            'pdf_file': forms.FileInput(attrs={
                'class': 'sv-file-input',
                'accept': '.pdf'
            }),
        }


class PaperEditForm(forms.ModelForm):
    tags_input = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'sv-input',
            'placeholder': 'e.g. machine-learning, NLP, transformer'
        })
    )

    class Meta:
        model = Paper
        fields = ['title', 'author', 'year', 'abstract', 'category']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'sv-input'}),
            'author': forms.TextInput(attrs={'class': 'sv-input'}),
            'year': forms.NumberInput(attrs={'class': 'sv-input'}),
            'abstract': forms.Textarea(attrs={
                'class': 'sv-input sv-textarea',
                'rows': 4
            }),
            'category': forms.Select(attrs={'class': 'sv-input'}),
        }


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'sv-input sv-textarea',
                'placeholder': 'Write your research notes here...',
                'rows': 4
            })
        }


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'message']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'sv-input',
                'placeholder': 'Your full name'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'sv-input',
                'placeholder': 'you@example.com'
            }),
            'message': forms.Textarea(attrs={
                'class': 'sv-input sv-textarea',
                'placeholder': 'How can we help you?',
                'rows': 5
            }),
        }


class ProfileForm(forms.ModelForm):
    first_name = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'sv-input'})
    )
    last_name = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'sv-input'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'sv-input'})
    )

    class Meta:
        model = UserProfile
        fields = ['bio', 'institution', 'avatar']
        widgets = {
            'bio': forms.Textarea(attrs={
                'class': 'sv-input sv-textarea',
                'rows': 3,
                'placeholder': 'Tell us about your research...'
            }),
            'institution': forms.TextInput(attrs={
                'class': 'sv-input',
                'placeholder': 'University or institution'
            }),
            'avatar': forms.FileInput(attrs={
                'class': 'sv-file-input'
            }),
        }