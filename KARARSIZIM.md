# Kararsızım: Proje Planı

> Bu dosya projenin tek doğru kaynağıdır. Claude Code her fazdan önce bu dosyayı okur ve yalnızca istenen fazı uygular.

## Bu dosya nasıl kullanılır?

1. Boş bir proje klasörü aç, bu dosyayı `KARARSIZIM.md` adıyla köke koy.
2. Claude Code'u bu klasörde başlat.
3. [Bölüm 9](#9-fazlar)'daki fazları sırayla uygula. Her fazın sonunda yapıştırmaya hazır bir **prompt** var.
4. Faz bitince "Kabul kriterleri"ni kendin de dene. Sorun yoksa sonraki faza geç.

Her fazı yeni bir oturumda (`/clear` sonrası) başlatmak iyi sonuç verir: gereken bilgi zaten bu dosyada ve kodda.

### İlerleme

- [x] Faz 0: İskelet
- [x] Faz 1: Üyelik
- [x] Faz 2: Anket oluşturma ve listeleme
- [x] Faz 3: Oylama
- [x] Faz 4: Arayüz cilası
- [ ] Faz 5: Supabase ve Vercel ile yayın

---

## 1. Ürün özeti

**Kararsızım**, insanların kararsız kaldığı konularda diğer kullanıcılara danıştığı bir anket platformudur.

> Örnek: "Bugün sinemaya mı gitsem, restorana mı?" → 2-5 seçenek → herkes oylar → karar kolaylaşır.

**Hedef kitle:** Gençler. Çoğu telefondan girecek, bu yüzden tasarım önce mobil için yapılır.

**Şu anki hedef:** Çalışan, yayında olan sade bir prototip.

### Kim ne yapabilir?

| İşlem | Misafir | Üye |
|---|:---:|:---:|
| Tüm anketleri görme | ✅ | ✅ |
| Oy verme | ✅ | ✅ |
| Anket oluşturma | ❌ (üyeliğe yönlendirilir) | ✅ |
| Kendi anketini silme | ❌ | ✅ |

### Kapsam dışı (prototipte YAPILMAYACAK)

- Takip, takipçi veya kişiselleştirilmiş akış. Her kullanıcı her anketi görür. Bu kalıcı bir ürün kararıdır.
- Yorum, beğeni, mesajlaşma, bildirim
- Görsel yükleme, kategori, etiket, arama
- Sosyal medya ile giriş, e-posta doğrulama, e-posta ile parola sıfırlama
- Canlı güncellenen sonuçlar, karanlık mod, mobil uygulama

---

## 2. İş kuralları

### 2.1 Belirlenmiş kurallar

- Bir ankette **en az 2, en fazla 5** seçenek olur.
- Kayıt için **e-posta, parola ve kullanıcı adı** gerekir.
- Anketlerde yalnızca **kullanıcı adı** görünür. **E-posta hiçbir herkese açık sayfada, HTML'de, JSON yanıtında veya hata mesajında yer almaz.**
- Misafirler oy verebilir, anket oluşturamaz.

### 2.2 Varsayılan kararlar

Bunlar başta belirtilmemişti. Makul varsayımlarla dolduruldu, **istemediğini Faz 0'dan önce bu tabloda değiştir.**

| Konu | Varsayılan |
|---|---|
| Oy sayısı | Her anket için kişi başı 1 oy |
| Oyu değiştirme | Yok, oy kesindir |
| Sonuçların görünmesi | Oy verdikten sonra. Öncesinde yalnızca toplam oy sayısı görünür (yönlendirmeyi önler). Anket sahibi sonuçları her zaman görür |
| Sahibinin oy vermesi | Kendi anketinde oy verebilir |
| Anketi düzenleme | Yok, yalnızca silme (oy verilmiş bir sorunun anlamı değişmesin) |
| Anket süresi | Süresiz |
| Giriş yöntemi | E-posta + parola |
| Soru uzunluğu | 5-140 karakter |
| Seçenek uzunluğu | 1-60 karakter |
| Kullanıcı adı | 3-20 karakter; `a-z`, `0-9`, `_`; küçük harfe çevrilir; benzersiz |
| Günlük anket sınırı | Üye başına son 24 saatte 10 anket |
| Sıralama | "En yeni" (varsayılan) ve "En çok oylanan" |

### 2.3 Tekrar oyu önleme

- **Üye:** `user` üzerinden, veritabanı kısıtıyla tek oy.
- **Misafir:** Tarayıcıya verilen rastgele ve imzalı `visitor_id` çerezi üzerinden, yine veritabanı kısıtıyla tek oy.
- **Misafirken oy verip sonra giriş yapan kişi:** Misafir oyları hesabına aktarılır. Aynı ankette zaten üye oyu varsa misafir oyu silinir.
- **IP'ye göre tek oy kuralı uygulanmaz.** Mobil operatörlerde, okul ve yurtlarda çok sayıda kişi aynı IP'yi paylaşır; gerçek kullanıcılar engellenirdi.

**Bilinen sınır:** Çerezini silen, gizli sekme açan veya hesabından çıkan biri yeniden oy verebilir. Prototip için kabul edildi.

---

## 3. Teknoloji

| Katman | Seçim |
|---|---|
| Dil | Python 3.13 |
| Framework | Django 5.2 LTS |
| Arayüz | Django şablonları + saf HTML, CSS, JavaScript |
| Yerel veritabanı | SQLite |
| Canlı veritabanı | Supabase (yalnızca yönetilen PostgreSQL olarak) |
| Kimlik doğrulama | Django'nun kendi sistemi |
| Yayın | Vercel |

**`requirements.txt`**

```text
Django>=5.2,<5.3
psycopg[binary]>=3.2,<4
dj-database-url>=2.3,<4
python-dotenv>=1.0,<2
```

### Teknik sınırlar

- React, Vue, Tailwind, Bootstrap, jQuery, npm veya derleme adımı **yok**.
- Supabase Auth, Supabase JS istemcisi, Django REST Framework, Celery, Redis, Docker **yok**.
- Listede olmayan bir paket gerekiyorsa önce kullanıcıya sorulur.

---

## 4. Klasör yapısı

```text
kararsizim/
├── CLAUDE.md
├── KARARSIZIM.md
├── manage.py
├── requirements.txt
├── .python-version            # 3.13
├── vercel.json                # Faz 5
├── .env                       # git'e girmez
├── .env.example
├── .gitignore
├── config/                    # settings.py, urls.py, wsgi.py
├── accounts/                  # User modeli, kayıt, giriş
├── polls/                     # Anket, seçenek, oy
│   ├── middleware.py          # visitor_id çerezi
│   ├── services.py            # oy verme ve oy aktarma mantığı
│   └── management/commands/seed_demo.py
├── templates/
│   ├── base.html
│   ├── 404.html, 500.html
│   ├── accounts/
│   └── polls/
├── static/
│   ├── css/                   # tokens.css, base.css, components.css
│   └── js/                    # poll-form.js, vote.js
└── scripts/
    └── prod_manage.py         # Faz 5
```

Testler her uygulamanın kendi `tests/` klasöründe durur.

---

## 5. Veri modeli

### `accounts.User` (`AbstractUser`'dan türer)

| Alan | Not |
|---|---|
| `email` | `EmailField(unique=True)`, küçük harfe çevrilerek saklanır |
| `username` | `max_length=20`, benzersiz, 2.2'deki biçim kuralı |

- `USERNAME_FIELD = "email"`, `REQUIRED_FIELDS = ["username"]`
- `AUTH_USER_MODEL = "accounts.User"` **ilk migration'dan önce** ayarlanmalıdır. Sonradan değiştirmek çok zahmetlidir.
- `__str__` kullanıcı adını döndürür. Varsayılan davranış `USERNAME_FIELD`'ı, yani e-postayı döndürür ve şablonda `{{ user }}` yazıldığında e-postayı sızdırır.
- Kullanıcı adı önce `^[A-Za-z0-9_]{3,20}$` kuralıyla tam eşleşme (`re.fullmatch`) olarak doğrulanır, sonra küçük harfe çevrilir. Bu sıra Türkçe `İ/ı` dönüşüm sorunlarını engeller.
- Yasaklı kullanıcı adları: `admin`, `yonetici`, `moderator`, `kararsizim`, `destek`, `misafir`.

### `polls.Poll`

| Alan | Not |
|---|---|
| `author` | FK → User, `CASCADE`, `related_name="polls"` |
| `question` | `CharField(max_length=140)` |
| `is_hidden` | `BooleanField(default=False)`, yöneticinin uygunsuz içeriği gizlemesi için |
| `created_at` | `auto_now_add`, indeksli |

### `polls.Option`

| Alan | Not |
|---|---|
| `poll` | FK → Poll, `CASCADE`, `related_name="options"` |
| `text` | `CharField(max_length=60)` |
| `position` | `PositiveSmallIntegerField`, 1-5 |

Kısıtlar: `(poll, position)` benzersiz; `position` 1 ile 5 arasında.

### `polls.Vote`

| Alan | Not |
|---|---|
| `poll` | FK → Poll, `CASCADE`, `related_name="votes"` |
| `option` | FK → Option, `CASCADE`, `related_name="votes"` |
| `user` | FK → User, `CASCADE`, boş olabilir |
| `visitor_id` | `UUIDField`, boş olabilir |
| `created_at` | `auto_now_add` |

Kısıtlar:

- `user` ve `visitor_id` alanlarından **tam olarak biri** dolu (`CheckConstraint`)
- `(poll, user)` benzersiz, koşul: `user` dolu
- `(poll, visitor_id)` benzersiz, koşul: `visitor_id` dolu

Oy sayıları ayrı bir sütunda tutulmaz, `Count` ile hesaplanır. Prototip ölçeğinde yeterli ve tutarsızlık riski yok.

---

## 6. Sayfalar ve adresler

| Adres | Metot | Erişim | Açıklama |
|---|---|---|---|
| `/` | GET | Herkes | Anket akışı. `?sirala=yeni\|populer`, `?sayfa=2`, sayfa başı 12 |
| `/anket/<id>/` | GET | Herkes | Anket detayı, oylama, sonuç, bağlantıyı kopyala |
| `/anket/<id>/oy/` | POST | Herkes | Oy verme |
| `/anket/yeni/` | GET, POST | Üye | Anket oluşturma |
| `/anket/<id>/sil/` | GET, POST | Sahibi | Onay sayfası ve silme |
| `/anketlerim/` | GET | Üye | Kendi anketleri |
| `/kayit/` | GET, POST | Misafir | Kayıt |
| `/giris/` | GET, POST | Misafir | Giriş |
| `/cikis/` | POST | Üye | Çıkış |
| `/yonetim/` | - | Yönetici | Django admin |

### Oy verme akışı

`POST /anket/<id>/oy/`, alan: `option_id`

1. Anket var mı ve gizli değil mi? Değilse 404.
2. Seçenek **bu ankete** ait mi? Değilse 400.
3. Oyu `transaction.atomic()` içinde oluştur. `IntegrityError` gelirse kişi daha önce oy vermiştir. Yalnızca "önce kontrol et, sonra ekle" yaklaşımı eşzamanlı isteklerde yetmez, asıl güvence veritabanı kısıtıdır.
4. JavaScript isteğinde (`Accept: application/json`) JSON döner, normal formda anket sayfasına yönlendirir.

Başarılı yanıt:

```json
{
  "poll_id": 12,
  "total_votes": 48,
  "selected_option_id": 31,
  "options": [
    {"id": 31, "votes": 30, "percent": 63},
    {"id": 32, "votes": 18, "percent": 37}
  ]
}
```

- Daha önce oy verilmişse durum kodu `409`, gövde yine güncel sonuçlar ve kişinin ilk seçimi.
- Diğer hatalarda `{"error": "Kullanıcıya gösterilecek Türkçe mesaj"}`.
- Oy vermemiş kişiye seçenek bazındaki sayılar **HTML içinde gizli olarak bile gönderilmez**. Anket sahibi bu kuralın dışındadır: oy vermemiş olsa da sonuçları görür.
- Yüzdeler tam sayıdır ve toplamları 100 eder (en büyük kalan yöntemi).

---

## 7. Arayüz ve tasarım

### 7.1 Fikir

Açık ve sakin bir zemin, üzerinde canlı renkler. Rengin görevi var: **her seçeneğin kendi rengi olur.** Renk, oylamadan sonuç çubuğuna kadar o seçenekle birlikte taşınır. Sayfanın geri kalanı sade kalır ki seçenekler öne çıksın.

**İmza öge:** Oy verilince seçenek düğmesi yerinde kalır ve kendi rengiyle soldan sağa dolarak sonuç çubuğuna dönüşür. Kullanıcı ayrı bir sonuç ekranına gitmez.

### 7.2 Tasarım değişkenleri (`tokens.css`)

```css
:root {
  /* Zemin ve metin */
  --bg: #FBFAFF;
  --surface: #FFFFFF;
  --ink: #1B1440;
  --muted: #625C80;
  --line: #E4E0F2;          /* dekoratif ayraç */
  --field-border: #8A84A8;  /* form alanı kenarlığı */

  /* Marka */
  --primary: #5B2EFF;       /* üzerinde beyaz metin */
  --danger: #C4221A;

  /* Seçenek renkleri: position 1-5 */
  --opt-1: #FF6B5E;  --opt-1-soft: #FFE7E4;  /* mercan */
  --opt-2: #3DA9FF;  --opt-2-soft: #DDF0FF;  /* gökyüzü */
  --opt-3: #FFBE1A;  --opt-3-soft: #FFF1C7;  /* güneş */
  --opt-4: #1CC79A;  --opt-4-soft: #D6F7EC;  /* nane */
  --opt-5: #F265BD;  --opt-5-soft: #FDE1F3;  /* fuşya */

  /* Biçim */
  --radius-card: 20px;
  --radius-control: 14px;
  --font-display: "Bricolage Grotesque", system-ui, sans-serif;
  --font-body: "Figtree", system-ui, sans-serif;
}
```

- Seçenek renklerinin üzerinde metin **her zaman `--ink`** olur, beyaz olmaz (kontrast yetmez).
- Fontlar Google Fonts'tan gelir. `ğ ü ş ı ö ç İ` harflerinin doğru göründüğü kontrol edilir.
- Renkler yalnızca bu değişkenlerden kullanılır, CSS'e dağınık hex kod yazılmaz.

### 7.3 Ana ögeler

- **Üst çubuk:** Solda "Kararsızım" yazısı, sağda "Anket oluştur". Misafire "Giriş yap", üyeye "Anketlerim" ve "Çıkış yap". Dar ekranda taşmaz.
- **Anket kartı:** `@kullaniciadi · 5 dk önce`, soru, renkli seçenekler, toplam oy. Akıştan ayrılmadan oy verilebilir.
- **Akış:** Mobilde tek sütun, geniş ekranda en fazla iki sütun.
- **Anket formu:** İki seçenekle başlar, "Seçenek ekle" ile beşe çıkar. İki seçenek kaldığında silme düğmesi görünmez. Karakter sayacı vardır.
- **Boş durum:** "Henüz anket yok. İlk kararsız sen ol!" ve anket oluşturma düğmesi.

### 7.4 Dil

- Arayüz tamamen Türkçe, "sen" dili, kısa ve samimi.
- Hata mesajı sorunu ve çözümü söyler: "Bu kullanıcı adı alınmış. Başka bir tane dene."
- `LANGUAGE_CODE = "tr"`, `TIME_ZONE = "Europe/Istanbul"`, `USE_TZ = True`, `<html lang="tr">`.

### 7.5 Erişilebilirlik

- 360 px genişlikte yatay kaydırma olmaz, dokunma alanları en az 44 px'tir.
- Tüm işlemler klavyeyle yapılabilir, odak çerçevesi görünür.
- Seçilen seçenek yalnızca renkle değil, onay işareti ve metinle de belirtilir.
- Oy sonucu `aria-live="polite"` ile duyurulur.
- `prefers-reduced-motion` açıkken animasyon kapanır.
- Oylama ve anket oluşturma **JavaScript kapalıyken de** çalışır.

---

## 8. Güvenlik ve ayarlar

### 8.1 Kurallar

- Tüm POST isteklerinde CSRF koruması açık kalır, `csrf_exempt` kullanılmaz.
- Kullanıcı metinlerinde `|safe` ve `innerHTML` kullanılmaz, JavaScript'te `textContent` kullanılır.
- Yetki kontrolü sunucuda yapılır. Başkasının anketini silme denemesi 404 döner.
- Girişten sonraki `next` adresi yalnızca site içi adres olabilir (`url_has_allowed_host_and_scheme`).
- Django'nun parola doğrulayıcıları açık kalır.
- `visitor_id` çerezi: `set_signed_cookie`, `HttpOnly`, `SameSite=Lax`, canlıda `Secure`, 1 yıl ömürlü. Çerez yoksa veya imzası geçersizse middleware sayfa ilk açıldığında yenisini verir.
- Gizli bilgiler koda, commit'e veya sohbete yazılmaz.

### 8.2 Ortam değişkenleri

| Değişken | Yerel `.env` | Vercel |
|---|---|---|
| `SECRET_KEY` | Rastgele değer | Farklı, rastgele değer |
| `DEBUG` | `True` | `False` |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1` | `proje-adin.vercel.app` |
| `CSRF_TRUSTED_ORIGINS` | boş | `https://proje-adin.vercel.app` |
| `DATABASE_URL` | **tanımlanmaz** (SQLite) | Supabase *Transaction pooler*, port `6543` |

### 8.3 Veritabanı ayarı

```python
DATABASE_URL = os.environ.get("DATABASE_URL")

if DATABASE_URL:
    DATABASES = {
        "default": dj_database_url.parse(
            DATABASE_URL, conn_max_age=0, ssl_require=True
        )
    }
    # Supabase transaction pooler sunucu taraflı imleçlerle uyumlu değildir.
    DATABASES["default"]["DISABLE_SERVER_SIDE_CURSORS"] = True
elif DEBUG:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    raise ImproperlyConfigured("DATABASE_URL canlı ortamda zorunludur.")
```

- Transaction pooler hazır sorguları (prepared statements) desteklemez. Django, psycopg 3 ile bunları varsayılan olarak kapalı tutar; `prepare_threshold` ayarı **eklenmez**.
- `DEBUG` tanımlı değilse `False` kabul edilir. `SECRET_KEY` yoksa uygulama başlamaz.

### 8.4 Yalnızca canlı ortam (`DEBUG=False`)

- `SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")`
- `SESSION_COOKIE_SECURE = True`, `CSRF_COOKIE_SECURE = True`
- Statik dosyalar için `ManifestStaticFilesStorage`

---

## 9. Fazlar

### Her fazda geçerli çalışma kuralları

1. Önce bu dosyayı ve mevcut kodu oku, kısa bir plan yaz, sonra uygula.
2. **Yalnızca istenen fazı yap.** Sonraki fazlara ait kod yazma.
3. İş kurallarını etkileyen bir belirsizlik varsa sor. Küçük teknik ayrıntılarda en sade seçeneği seç ve sonunda belirt.
4. Kod, değişken ve dosya adları İngilizce; arayüz metinleri Türkçe.
5. Faz sonunda `python manage.py check`, `python manage.py makemigrations --check --dry-run` ve `python manage.py test` hatasız geçmeli.
6. Kabul kriterlerini tek tek doğrula. Doğrulayamadığını açıkça söyle.
7. Bitince "İlerleme" listesinde fazı işaretle, kullanıcının elle deneyeceği adımları yaz ve dur. Commit için onay iste.

---

### Faz 0: İskelet

**Amaç:** Çalışan boş proje ve doğru temeller.

**Yapılacaklar**

- Git deposu, sanal ortam, `requirements.txt`, `.python-version`, `.gitignore`, `.env.example`
- `.gitignore`: `.env*` (`!.env.example` istisnasıyla), `.venv/`, `db.sqlite3`, `staticfiles/`, `.vercel/`, `__pycache__/`
- `config` projesi, `accounts` ve `polls` uygulamaları
- Bölüm 8'deki ayarlar, `STATIC_ROOT = BASE_DIR / "staticfiles"`
- Özel `User` modeli ve ilk migration
- `tokens.css`, `base.css`, `base.html` ve geçici ana sayfa
- En fazla 40 satırlık `CLAUDE.md`: proje özeti, sık kullanılan komutlar, çalışma kuralları ve "her fazdan önce `KARARSIZIM.md` dosyasını oku" talimatı

**Kabul kriterleri**

- [ ] `runserver` ile ana sayfa açılıyor, font ve renkler uygulanmış
- [ ] `createsuperuser` çalışıyor, `/yonetim/` adresine e-posta ile girilebiliyor
- [ ] `str(user)` kullanıcı adını döndürüyor (test var)
- [ ] `.env` git tarafından izlenmiyor

**Prompt**

```text
KARARSIZIM.md dosyasını baştan sona oku. Yalnızca Faz 0'ı uygula. Önce kısa
planını yaz, sonra başla. Özel User modelini ilk migration'dan önce kurduğundan
emin ol. Bitince kabul kriterlerini tek tek doğrula ve dur.
```

---

### Faz 1: Üyelik

**Amaç:** Kayıt, giriş ve çıkış.

**Yapılacaklar**

- Kayıt formu: e-posta, kullanıcı adı, parola, parola tekrarı
- Kayıttan sonra otomatik giriş
- E-posta ve parola ile giriş (büyük/küçük harf fark etmez), POST ile çıkış
- `next` desteği: kullanıcı kaldığı yere döner
- Kayıt formunda not: "Anketlerinde yalnızca kullanıcı adın görünür. E-postan gizli kalır."
- Üst çubuğun misafir ve üye halleri
- Admin'de kullanıcı yönetimi

**Kabul kriterleri**

- [ ] Kayıt, çıkış ve yeniden giriş sorunsuz
- [ ] `Ayse` ve `ayse` aynı kullanıcı adı, `A@x.com` ve `a@x.com` aynı e-posta sayılıyor
- [ ] Geçersiz ve yasaklı kullanıcı adları anlaşılır Türkçe mesajla reddediliyor
- [ ] Hatalı girişte mesaj, e-postanın kayıtlı olup olmadığını söylemiyor
- [ ] `next=https://kotu-site.com` dış siteye yönlendirmiyor
- [ ] Bu kuralların testleri var

**Prompt**

```text
KARARSIZIM.md dosyasını ve mevcut kodu oku. Yalnızca Faz 1'i uygula. Django'nun
hazır kimlik doğrulama yapılarını kullan, Supabase Auth kullanma. Bitince kabul
kriterlerini tek tek doğrula ve dur.
```

---

### Faz 2: Anket oluşturma ve listeleme

**Amaç:** Üyeler anket oluşturur, herkes görür. Oylama henüz yok.

**Yapılacaklar**

- `Poll` ve `Option` modelleri, kısıtlar, migration, admin (gizleme işlemiyle)
- Anket oluşturma formu. JavaScript kapalıyken 5 alanın tümü görünür, son 3'ü isteğe bağlıdır
- Sunucuda doğrulama: 2-5 dolu seçenek, boşlukların kırpılması, aynı seçeneğin tekrarlanmaması, günlük sınır
- Anket ve seçeneklerin tek `transaction.atomic()` içinde kaydedilmesi
- Akış (şimdilik yalnızca "En yeni"), sayfalama, detay, Anketlerim, silme
- `seed_demo` komutu: yaklaşık 15 Türkçe örnek anket, yalnızca `DEBUG=True` iken çalışır

**Kabul kriterleri**

- [ ] Misafir "Anket oluştur"a basınca girişe gidiyor, giriş yapınca forma dönüyor
- [ ] 1 veya 6 seçenek, doğrudan POST ile gönderilse bile reddediliyor
- [ ] Doğrulama hatasında yazılanlar kaybolmuyor
- [ ] Başkasının anketi silinemiyor, gizli anket hiçbir yerde görünmüyor
- [ ] Sayfaların HTML çıktısında hiçbir e-posta geçmiyor (test var)
- [ ] Akıştaki sorgu sayısı anket sayısıyla artmıyor (`assertNumQueries`)

**Prompt**

```text
KARARSIZIM.md dosyasını ve mevcut kodu oku. Yalnızca Faz 2'yi uygula, oylama
kodunu yazma. Doğrulamaların sunucuda yapıldığından emin ol. Bitince kabul
kriterlerini tek tek doğrula ve dur.
```

---

### Faz 3: Oylama

**Amaç:** Projenin kalbi. Misafir ve üye oy verir, sonucu görür.

**Yapılacaklar**

- `Vote` modeli ve üç kısıtı
- `visitor_id` middleware'i
- `services.py`: oy verme, sonuç hesaplama, misafir oylarını aktarma
- Giriş ve kayıt sırasında aktarma (`user_logged_in` sinyali)
- Oy adresi, JSON ve normal form yanıtı
- `vote.js`: sayfa yenilenmeden sonuç, istek sürerken düğmelerin kilitlenmesi, ağ hatasında mesaj ve yeniden deneme
- Seçeneklerin sonuç çubuğuna dönüşmesi
- "En çok oylanan" sıralaması

**Kabul kriterleri**

- [ ] Misafir ve üye oy verebiliyor, ikisi de ikinci kez veremiyor
- [ ] Başka ankete ait `option_id` reddediliyor
- [ ] Oy vermeden sayfa kaynağında seçenek sayıları görünmüyor (anket sahibi hariç)
- [ ] Misafirken verilen oy girişten sonra hesaba geçiyor, çakışmada tek oy kalıyor
- [ ] Yüzde toplamı 100 (3 seçenekte 1'er oy durumu test edildi), 0 oyda hata yok
- [ ] JavaScript kapalıyken oylama çalışıyor
- [ ] Bu kuralların testleri var

**Prompt**

```text
KARARSIZIM.md dosyasını ve mevcut kodu oku. Yalnızca Faz 3'ü uygula. Bölüm 2.3,
5 ve 6'daki kurallara birebir uy. Tekrar oyu veritabanı kısıtıyla engelle. Önce
servis katmanını ve testlerini, sonra arayüzü yaz. Bitince kabul kriterlerini
tek tek doğrula ve dur.
```

---

### Faz 4: Arayüz cilası

**Amaç:** Çalışan ürünü, gençlerin kullanmak isteyeceği bir ürüne dönüştürmek.

**Yapılacaklar**

- Bütün sayfaların Bölüm 7'ye göre gözden geçirilmesi
- Sonuç çubuğu animasyonu
- Boş, hata, yükleniyor ve başarı durumları
- 404 ve 500 sayfaları, favicon, sayfa başlıkları
- Paylaşım için Open Graph etiketleri (soru ve site adı, oy sonucu olmadan)
- "Bağlantıyı kopyala" düğmesi

**Kabul kriterleri**

- [ ] 360, 768 ve 1280 px genişliklerde taşma yok
- [ ] 140 karakterlik soru ve 60 karakterlik boşluksuz seçenek düzeni bozmuyor
- [ ] Yalnızca klavyeyle kayıt, anket oluşturma ve oylama tamamlanabiliyor
- [ ] Türkçe karakterler tüm fontlarda düzgün
- [ ] Önceki fazların testleri hâlâ geçiyor

**Prompt**

```text
KARARSIZIM.md dosyasını ve mevcut kodu oku. Yalnızca Faz 4'ü uygula. Bölüm 7'deki
tasarım değişkenlerine bağlı kal, iş mantığını değiştirme, CSS framework'ü ekleme.
Tarayıcı aracın varsa ekran görüntüsüyle kontrol et, yoksa bakmam gereken yerleri
listele. Bitince kabul kriterlerini tek tek doğrula ve dur.
```

---

### Faz 5: Supabase ve Vercel ile yayın

**Amaç:** Uygulamayı internete açmak.

**Senin yapacakların (promptdan önce)**

1. Supabase'de **Frankfurt (eu-central-1)** bölgesinde proje oluştur, veritabanı parolasını sakla.
2. Supabase proje ayarlarından **Data API'yi kapat**. Bu uygulama onu kullanmıyor. Açık kalırsa Django tabloları, e-postalar dahil, herkese açık API anahtarıyla erişilebilir hale gelebilir.
3. **Connect** ekranından iki bağlantı adresini al:
   - *Transaction pooler*, port `6543`: Vercel için
   - *Session pooler*, port `5432`: migration için
4. Projeyi GitHub'a gönder.
5. Yerelde `.env.production` dosyası oluştur ve içine `PROD_DATABASE_URL=` ile **Session pooler** adresini yaz. Parolanda özel karakter varsa URL içinde kodlanmalıdır (örneğin `@` yerine `%40`).

Parolaları ve bağlantı adreslerini Claude Code sohbetine yapıştırma.

**Claude Code'un yapacakları**

- `vercel.json` (fonksiyon, veritabanına yakın bölgede çalışsın):

```json
{
  "$schema": "https://openapi.vercel.sh/vercel.json",
  "regions": ["fra1"]
}
```

- `scripts/prod_manage.py`: `.env.production` dosyasını okur, `PROD_DATABASE_URL` değerini `DATABASE_URL` olarak ayarlar, onay ister ve yalnızca `migrate`, `showmigrations`, `createsuperuser` komutlarına izin verir. Bağlantı adresini ekrana yazmaz.
- Canlı ayarların `python manage.py check --deploy` ile kontrolü
- Kısa bir `README.md`: kurulum, test, yayınlama

**Vercel notları**

- Vercel, `manage.py` üzerinden Django'yu tanır, `WSGI_APPLICATION` değerini okur ve `STATIC_ROOT` tanımlıysa `collectstatic` işlemini kendisi yapar. Eski anlatımlardaki `builds`, `routes` ve `build_files.sh` **eklenmez**.
- `startproject` ile gelebilecek `ASGI_APPLICATION` ayarı tanımlanmaz, yalnızca WSGI kullanılır.
- Migration, Vercel derlemesi sırasında çalıştırılmaz, `prod_manage.py` ile elle çalıştırılır.
- Vercel'de dosya sistemi kalıcı değildir. SQLite ve yerel dosya kaydı canlıda kullanılmaz.

**Yayın sırası**

1. `python scripts/prod_manage.py migrate`
2. `python scripts/prod_manage.py createsuperuser`
3. Vercel'de GitHub deposunu içe aktar, Bölüm 8.2'deki değişkenleri **yalnızca Production** ortamına ekle. Önizleme dağıtımları canlı veritabanına bağlanmasın. Bu durumda önizleme derlemeleri değişken eksikliğinden başarısız olur, prototipte bu beklenen davranıştır.
4. Yayınla. Gerçek adres farklıysa `ALLOWED_HOSTS` ve `CSRF_TRUSTED_ORIGINS` değerlerini düzeltip yeniden yayınla.

**Kabul kriterleri**

- [x] Canlı adreste CSS ve fontlar yükleniyor, `/yonetim/` düzgün görünüyor
- [x] Kayıt, anket oluşturma, misafir oyu ve üye oyu canlıda çalışıyor
- [x] Yeniden yayınlamadan sonra veriler duruyor
- [x] Olmayan bir adres, hata ayıklama ekranı yerine özel 404 sayfasını gösteriyor
- [x] Supabase'de Data API kapalı
- [x] Depoda hiçbir gizli bilgi yok

**Prompt**

```text
KARARSIZIM.md dosyasını ve mevcut kodu oku. Yalnızca Faz 5'in "Claude Code'un
yapacakları" bölümünü uygula. .env ve .env.production dosyalarını açma, içeriklerini
isteme. Canlı veritabanında komut çalıştırma, o adımları bana bırak. Django'nun
Vercel kurulumu için güncel resmi belgeyi kontrol et. Bitince sırayla
yapacaklarımı yaz ve dur.
```

---

## 10. Herkese duyurmadan önce

Prototipi arkadaşlarınla denemek için gerekmez, geniş kitleye açmadan önce gerekir:

- [ ] KVKK aydınlatma metni, gizlilik politikası ve kullanım koşulları (e-posta topluyorsun ve çerez kullanıyorsun; bir hukukçuya danış)
- [ ] Parola sıfırlama e-postası. O zamana kadar parolayı yalnızca yönetici, admin panelinden değiştirebilir
- [ ] Hesap silme
- [ ] İçerik bildirme düğmesi
- [ ] Kayıt, giriş ve oylama için istek sınırlama
- [ ] Veritabanı yedekleme planı

## 11. Sonraki fikirler

Prototip kullanılmaya başlayınca gerçek ihtiyaca göre seçilir: anket bitiş süresi, kategoriler, arama, seçeneğe görsel ekleme, "kararımı verdim" bildirimi, paylaşım görseli.
