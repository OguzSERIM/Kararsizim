from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Count, Prefetch
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import services
from .forms import PollForm
from .models import Option, Poll, Vote

PAGE_SIZE = 12
SORT_OPTIONS = {"yeni", "populer"}


def _poll_queryset(request):
    user = request.user if request.user.is_authenticated else None
    return Poll.objects.select_related("author").prefetch_related(
        Prefetch("options", queryset=Option.objects.annotate(vote_count=Count("votes"))),
        Prefetch(
            "votes",
            queryset=Vote.objects.filter(services.viewer_filter(user, request.visitor_id)),
            to_attr="viewer_votes",
        ),
    )


def _paginate(request, queryset):
    page = Paginator(queryset, PAGE_SIZE).get_page(request.GET.get("sayfa"))
    polls = [services.prepare_poll(poll, request.user if request.user.is_authenticated else None)
             for poll in page.object_list]
    page.object_list = polls
    return page


def home(request):
    sort = request.GET.get("sirala", "yeni")
    if sort not in SORT_OPTIONS:
        sort = "yeni"
    polls = _poll_queryset(request).filter(is_hidden=False)
    if sort == "populer":
        polls = polls.annotate(vote_total=Count("votes")).order_by("-vote_total", "-created_at")
    else:
        polls = polls.order_by("-created_at")
    return render(
        request,
        "polls/home.html",
        {"page_obj": _paginate(request, polls), "sirala": sort},
    )


@login_required
def my_polls(request):
    polls = _poll_queryset(request).filter(author=request.user, is_hidden=False)
    return render(request, "polls/my_polls.html", {"page_obj": _paginate(request, polls)})


def detail(request, pk):
    poll = get_object_or_404(_poll_queryset(request), pk=pk, is_hidden=False)
    user = request.user if request.user.is_authenticated else None
    return render(
        request,
        "polls/poll_detail.html",
        {"poll": services.prepare_poll(poll, user)},
    )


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
                messages.success(request, "Anketin yayında. Şimdi paylaş!")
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
        messages.success(request, "Anket silindi.")
        return redirect("polls:my_polls")
    return render(request, "polls/poll_confirm_delete.html", {"poll": poll})


def _wants_json(request):
    return "application/json" in request.headers.get("Accept", "")


@require_POST
def vote(request, pk):
    poll = get_object_or_404(Poll, pk=pk, is_hidden=False)
    wants_json = _wants_json(request)

    try:
        option_id = int(request.POST.get("option_id", ""))
    except ValueError:
        option_id = None
    option = Option.objects.filter(poll=poll, pk=option_id).first() if option_id else None

    if option is None:
        if wants_json:
            return JsonResponse({"error": "Lütfen geçerli bir seçenek seç."}, status=400)
        return redirect(poll.get_absolute_url())

    user = request.user if request.user.is_authenticated else None
    try:
        services.cast_vote(poll, option, user, request.visitor_id)
    except services.AlreadyVoted as conflict:
        if wants_json:
            payload = services.vote_payload(poll, conflict.selected_option_id)
            return JsonResponse(payload, status=409)
        return redirect(poll.get_absolute_url())

    if wants_json:
        return JsonResponse(services.vote_payload(poll, option.pk))
    return redirect(poll.get_absolute_url())