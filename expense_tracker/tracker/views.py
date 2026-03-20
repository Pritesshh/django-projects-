from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import ExpenseForm, SignUpForm
from .models import Category, Expense


def ensure_default_categories(user):
    defaults = [
        ("Food & Dining", "🍕"),
        ("Transport", "🚗"),
        ("Shopping", "🛍️"),
        ("Bills & Utilities", "💡"),
        ("Entertainment", "🎬"),
        ("Health", "💊"),
        ("Education", "📚"),
        ("Other", "📦"),
    ]
    for name, icon in defaults:
        Category.objects.get_or_create(
            user=user,
            name=name,
            defaults={"icon": icon},
        )


def home(request):
    return render(request, "tracker/home.html")


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            ensure_default_categories(user)
            login(request, user)
            messages.success(request, "Welcome to Spendly!")
            return redirect("dashboard")
    else:
        form = SignUpForm()

    return render(request, "registration/signup.html", {"form": form})


@login_required
def dashboard(request):
    ensure_default_categories(request.user)

    today = timezone.now().date()
    month_start = today.replace(day=1)
    week_start = today - timedelta(days=today.weekday())

    expenses = Expense.objects.filter(user=request.user).order_by("-date", "-id")
    month_expenses = expenses.filter(date__gte=month_start)
    week_expenses = expenses.filter(date__gte=week_start)

    month_total = month_expenses.aggregate(Sum("amount"))["amount__sum"] or 0
    week_total = week_expenses.aggregate(Sum("amount"))["amount__sum"] or 0
    all_total = expenses.aggregate(Sum("amount"))["amount__sum"] or 0

    categories = (
        month_expenses.values("category__name", "category__icon")
        .annotate(total=Sum("amount"))
        .order_by("-total")[:6]
    )

    recent = expenses[:8]

    monthly_data = []
    for i in range(5, -1, -1):
        d = today - timedelta(days=30 * i)
        m_start = d.replace(day=1)

        if m_start.month == 12:
            m_end = m_start.replace(year=m_start.year + 1, month=1, day=1)
        else:
            m_end = m_start.replace(month=m_start.month + 1, day=1)

        m_total = (
            expenses.filter(date__gte=m_start, date__lt=m_end)
            .aggregate(Sum("amount"))["amount__sum"] or 0
        )

        monthly_data.append(
            {
                "month": m_start.strftime("%b"),
                "total": float(m_total),
            }
        )

    max_month = max((m["total"] for m in monthly_data), default=1) or 1

    for m in monthly_data:
        percent = int((m["total"] / max_month) * 100) if max_month else 0
        bucket = max(0, min(12, round((percent / 100) * 12)))
        m["percent"] = percent
        m["bucket"] = bucket

    context = {
        "month_total": month_total,
        "week_total": week_total,
        "all_total": all_total,
        "categories": categories,
        "recent": recent,
        "monthly_data": monthly_data,
        "expense_count": expenses.count(),
    }
    return render(request, "tracker/dashboard.html", context)


@login_required
def expense_add(request):
    ensure_default_categories(request.user)

    if request.method == "POST":
        form = ExpenseForm(request.POST, user=request.user)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.user = request.user
            expense.save()
            messages.success(request, "Expense added!")
            return redirect("dashboard")
    else:
        form = ExpenseForm(user=request.user)

    return render(
        request,
        "tracker/expense_form.html",
        {"form": form, "title": "Add Expense"},
    )


@login_required
def expense_edit(request, pk):
    ensure_default_categories(request.user)

    expense = get_object_or_404(Expense, pk=pk, user=request.user)

    if request.method == "POST":
        form = ExpenseForm(request.POST, instance=expense, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Expense updated!")
            return redirect("dashboard")
    else:
        form = ExpenseForm(instance=expense, user=request.user)

    return render(
        request,
        "tracker/expense_form.html",
        {"form": form, "title": "Edit Expense"},
    )


@login_required
def expense_delete(request, pk):
    expense = get_object_or_404(Expense, pk=pk, user=request.user)

    if request.method == "POST":
        expense.delete()
        messages.success(request, "Expense deleted!")
        return redirect("dashboard")

    return render(request, "tracker/expense_confirm_delete.html", {"expense": expense})