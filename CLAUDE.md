# Kararsızım: Claude Code çalışma notları

## Proje özeti
Kararsızım, kullanıcıların kararsız kaldıkları konularda diğerlerine danıştığı Türkçe bir anket platformu. Python 3.13, Django 5.2, saf HTML/CSS/JS, yerelde SQLite, canlıda Supabase PostgreSQL, yayın Vercel.

## Her fazdan önce
- `KARARSIZIM.md` dosyasını oku. Tek doğru kaynak odur.
- Yalnızca istenen fazı uygula. Sonraki fazların kodunu yazma.

## Sık kullanılan komutlar
```powershell
.\.venv\Scripts\Activate.ps1
python manage.py runserver
python manage.py test
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py createsuperuser
```

## Çalışma kuralları
- Ana dal `master`. Yeni işler `master` üzerinden yapılır, commit onay olmadan atılmaz.
- Kod, değişken ve dosya adları İngilizce; arayüz metinleri Türkçe ve "sen" dilinde.
- Listede olmayan paket eklenmez. Önce kullanıcıya sorulur.
- React, Tailwind, Bootstrap, jQuery, npm ve derleme adımı kullanılmaz.
- Renkler yalnızca `static/css/tokens.css` değişkenlerinden kullanılır.
- E-posta hiçbir herkese açık sayfada, HTML'de, JSON'da veya hata mesajında görünmez.
- Tüm POST formlarında CSRF açık kalır. `csrf_exempt` kullanılmaz.
- Kullanıcı metninde `|safe` ve `innerHTML` kullanılmaz.
- Gizli bilgiler (`.env`, `.env.production`) okunmaz, yazılmaz, commit edilmez.
- Testler her uygulamanın `tests/` klasöründe durur.
- Faz sonunda `check`, `makemigrations --check` ve `test` hatasız geçmeli.
