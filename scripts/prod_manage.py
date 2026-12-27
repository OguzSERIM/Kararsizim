"""Canlı veritabanında yalnızca izin verilen Django komutlarını çalıştırır.

Kullanım (proje kökünden):
    python scripts/prod_manage.py migrate
    python scripts/prod_manage.py showmigrations
    python scripts/prod_manage.py createsuperuser

Canlı bağlantı adresi .env.production dosyasındaki PROD_DATABASE_URL'dir.
Bağlantı adresi ve parolalar ekrana yazılmaz.
"""

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = ROOT_DIR / ".env.production"
ALLOWED_COMMANDS = ("migrate", "showmigrations", "createsuperuser")
FORBIDDEN_PREFIXES = ("--settings", "--pythonpath", "--database")


def parse_env_file(path):
    """KEY=VALUE satırlarını okur. Hata mesajında satır içeriği yer almaz."""
    values = {}
    for number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ValueError(f".env.production dosyasında {number}. satır geçersiz.")
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def validate_command(args):
    """İzin verilen komutu ve güvenli seçenekleri doğrular. Hata mesajını döndürür."""
    if not args:
        return "Komut belirtilmedi. İzin verilenler: " + ", ".join(ALLOWED_COMMANDS)
    if args[0] not in ALLOWED_COMMANDS:
        return "Bu komut canlıda çalıştırılamaz. İzin verilenler: " + ", ".join(ALLOWED_COMMANDS)
    for arg in args[1:]:
        if arg.startswith(FORBIDDEN_PREFIXES):
            return "Bu seçenek canlı betikte kullanılamaz."
    return None


def build_environment(values):
    """Canlı ortam değişkenlerini hazırlar. DEBUG her zaman False olur."""
    if not values.get("PROD_DATABASE_URL"):
        raise ValueError(".env.production dosyasında PROD_DATABASE_URL tanımlı değil.")
    env = {key: value for key, value in values.items() if key != "PROD_DATABASE_URL"}
    env["DATABASE_URL"] = values["PROD_DATABASE_URL"]
    env["DEBUG"] = "False"
    env["DJANGO_SETTINGS_MODULE"] = "config.settings"
    return env


def confirm(command):
    print(f"Canlı veritabanında '{command}' komutu çalışacak.")
    answer = input("Devam etmek istiyor musun? [e/H]: ").strip().lower()
    return answer in ("e", "evet")


def main(argv):
    error = validate_command(argv)
    if error:
        print(error)
        return 2

    if not ENV_FILE.exists():
        print(".env.production dosyası bulunamadı.")
        return 2
    try:
        env = build_environment(parse_env_file(ENV_FILE))
    except ValueError as problem:
        print(str(problem))
        return 2

    if not confirm(argv[0]):
        print("İptal edildi.")
        return 1

    os.environ.update(env)
    sys.path.insert(0, str(ROOT_DIR))

    from django.core.management import execute_from_command_line

    execute_from_command_line(["manage.py", *argv])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))