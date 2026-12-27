from datetime import timedelta

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from polls.models import Option, Poll

DEMO_EMAIL_DOMAIN = "ornek.test"

DEMO_POLLS = [
    ("Bugün sinemaya mı gitsem, restorana mı?", ["Sinema", "Restoran"]),
    ("Hafta sonu nereye gidelim?", ["Sahil", "Dağ", "Şehir turu"]),
    ("Yeni telefon mu alayım, yoksa bekleyeyim mi?", ["Hemen al", "Bekle", "İkinci el bak"]),
    ("Kahve mi çay mı?", ["Kahve", "Çay"]),
    ("Final için hangi çalışma yöntemi?", ["Konu özeti", "Soru çözmek", "Videolu anlatım", "Grup çalışması"]),
    ("Akşam yemeğinde ne yiyelim?", ["Makarna", "Pizza", "Köfte", "Salata", "Mantı"]),
    ("Bu yaz tatili nerede geçirelim?", ["Antalya", "Ege", "Karadeniz"]),
    ("Kitap mı okuyayım, dizi mi izleyeyim?", ["Kitap", "Dizi"]),
    ("Yeni işe başvurayım mı?", ["Evet", "Hayır", "Biraz daha düşüneyim"]),
    ("Bisiklet mi alsam, koşuya mı başlasam?", ["Bisiklet", "Koşu"]),
    ("Hangi dile odaklanayım?", ["İngilizce", "Almanca", "İspanyolca"]),
    ("Haftasonu uyumak mı, erken kalkıp yürüyüş mü?", ["Uyumak", "Yürüyüş"]),
    ("Arkadaşımın düğününe gideyim mi?", ["Giderim", "Gitmem", "Kısa bir uğrarım"]),
    ("Ev arkadaşımla ortak mutfak düzenini nasıl kuralım?", ["Nöbet listesi", "Her gün paylaşımlı", "Haftalık temizlik"]),
    ("Doğum günü hediyesi ne olsun?", ["Kitap", "Çiçek", "Deneyim hediyesi"]),
]


class Command(BaseCommand):
    help = "Yerel geliştirme için örnek anketler oluşturur (yalnızca DEBUG=True iken)."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("seed_demo yalnızca DEBUG=True iken çalışır.")

        if Poll.objects.filter(author__email__endswith=f"@{DEMO_EMAIL_DOMAIN}").exists():
            self.stdout.write("Demo anketler zaten var, atlandı.")
            return

        authors = []
        for number in range(1, 6):
            user, _ = User.objects.get_or_create(
                email=f"demo{number}@{DEMO_EMAIL_DOMAIN}",
                defaults={"username": f"demo_{number}"},
            )
            authors.append(user)

        with transaction.atomic():
            for index, (question, option_texts) in enumerate(DEMO_POLLS):
                poll = Poll.objects.create(
                    author=authors[index % len(authors)],
                    question=question,
                )
                # Ankete göre zamanı ayarlar ki akış sıralaması anlamlı görünsün.
                Poll.objects.filter(pk=poll.pk).update(
                    created_at=timezone.now() - timedelta(minutes=index * 17)
                )
                Option.objects.bulk_create(
                    Option(poll=poll, text=text, position=position)
                    for position, text in enumerate(option_texts, start=1)
                )

        self.stdout.write(self.style.SUCCESS(f"{len(DEMO_POLLS)} demo anket oluşturuldu."))