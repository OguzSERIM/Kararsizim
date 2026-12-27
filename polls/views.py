from django.shortcuts import render


def home(request):
    # Geçici ana sayfa. Anket akışı Faz 2'de eklenecek.
    return render(request, "polls/home.html")