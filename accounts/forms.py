from django import forms
from django.contrib.auth import password_validation
from django.contrib.auth.forms import AuthenticationForm, UserChangeForm, UserCreationForm
from django.core.exceptions import ValidationError

from .models import User
from .validators import validate_username


class NormalizedAccountMixin:
    """E-postayı ve kullanıcı adını benzersizlik kontrolünden önce küçük harfe çevirir."""

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email=email).exists():
            raise ValidationError(
                "Bu e-posta ile zaten bir hesap var. Giriş yapmayı dene."
            )
        return email

    def clean_username(self):
        raw = self.cleaned_data["username"]
        validate_username(raw)  # Önce ham değer, sonra küçük harf.
        username = raw.lower()
        if User.objects.filter(username=username).exists():
            raise ValidationError(
                "Bu kullanıcı adı alınmış. Başka bir tane dene."
            )
        return username


class RegisterForm(NormalizedAccountMixin, forms.ModelForm):
    email = forms.EmailField(label="E-posta", max_length=254)
    username = forms.CharField(label="Kullanıcı adı", max_length=20)
    password1 = forms.CharField(
        label="Parola",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )
    password2 = forms.CharField(
        label="Parola tekrarı",
        strip=False,
        widget=forms.PasswordInput(attrs={"autocomplete": "new-password"}),
    )

    class Meta:
        model = User
        fields = ("email", "username")

    def clean(self):
        cleaned = super().clean()
        password1 = cleaned.get("password1")
        password2 = cleaned.get("password2")
        if password1 and password2 and password1 != password2:
            self.add_error("password2", "Parolalar eşleşmiyor.")
        if password1:
            candidate = User(
                email=cleaned.get("email", ""), username=cleaned.get("username", "")
            )
            try:
                password_validation.validate_password(password1, user=candidate)
            except ValidationError as error:
                self.add_error("password1", error)
        return cleaned

    def save(self, commit=True):
        return User.objects.create_user(
            email=self.cleaned_data["email"],
            username=self.cleaned_data["username"],
            password=self.cleaned_data["password1"],
        )


class AdminUserCreationForm(NormalizedAccountMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("email", "username")


class AdminUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = "__all__"


class EmailAuthenticationForm(AuthenticationForm):
    username = forms.EmailField(label="E-posta")
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "E-posta veya parola hatalı.",
        "inactive": "Bu hesap etkin değil.",
    }

    def clean_username(self):
        # E-posta büyük/küçük harf duyarsızdır; kayıtlar küçük harfle tutulur.
        return self.cleaned_data["username"].strip().lower()