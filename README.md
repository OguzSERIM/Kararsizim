# Kararsızım

Türkçe bir anket platformu. Django 5.2, Python 3.13, yerelde SQLite, canlıda Supabase PostgreSQL, yayın Vercel.

## Kurulum (yerel)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

`.env` dosyasında `SECRET_KEY` değerini rastgele uzun bir metinle değiştirin.

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo
python manage.py runserver
```

## Test

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

## Yayın

1. `.env.production` dosyasını yerelde oluşturun (git'e girmez). İçinde `SECRET_KEY`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` ve `PROD_DATABASE_URL` (Supabase Session pooler, port 5432) bulunur.
2. Canlı veritabanını hazırlayın:
   ```powershell
   python scripts/prod_manage.py migrate
   python scripts/prod_manage.py createsuperuser
   ```
3. Vercel'de GitHub deposunu içe aktarın. Ortam değişkenlerini yalnızca **Production** ortamına ekleyin: `SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `DATABASE_URL` (Supabase Transaction pooler, port 6543).
4. Kontrol:
   ```powershell
   $env:DEBUG="False"; python manage.py check --deploy
   ```

Migration derleme sırasında çalışmaz. Şema değişikliklerini `scripts/prod_manage.py` ile elle uygulayın.