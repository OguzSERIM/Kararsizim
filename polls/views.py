from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render

from . import services
from .forms import PollForm
from .models import Poll

PAGE_SIZE = 12


def _paginate(request, queryset):
    return Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("sayfa"))


def home(request):
    polls = (
        Poll.objects.filter(is_hidden=False)
        .select_related("author")
        .prefetch_related("options")
    )
    return render(request, "polls/home.html", {"page_obj": _paginate(request, polls)})


@login_required
def my_polls(request):
    polls = (
        Poll.objects.filter(author=request.user, is_hidden=False)
        .select_related("author")
        .prefetch_related("options")
    )
    return render(request, "polls/my_polls.html", {"page_obj": _paginate(request, polls)})


def detail(request, pk):
    poll = get_object_or_404(
        Poll.objects.select_related("author").prefetch_related("options"),
        pk=pk,
        is_hidden=False,
    )
    is_owner = request.user.is_authenticated and poll.author_id == request.user.pk
    return render(request, "polls/poll_detail.html", {"poll": poll, "is_owner": is_owner})


@login_required
def create(request):
    if request.method == "POST":
        form = PollForm(request.POST)
        if form.is_valid():
            try:
                poll = services.create_poll(
                    request.user,
                    form.cleaned_data["question"],
                    form.cleaned_data["options"],
                )
            except ValidationError as error:
                form.add_error(None, error)
            else:
                return redirect(poll.get_absolute_url())
    else:
        form = PollForm()
    return render(request, "polls/poll_form.html", {"form": form})


@login_required
def delete(request, pk):
    # Yalnızca sahibi görebilir ve silebilir. Başkasının anketi 404 döner.
    poll = get_object_or_404(Poll, pk=pk, author=request.user, is_hidden=False)
    if request.method == "POST":
        poll.delete()
        return redirect("polls:my_polls")
    return render(request, "polls/poll_confirm_delete.html", {"poll": poll})