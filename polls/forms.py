from django import forms

OPTION_FIELDS = [f"option_{i}" for i in range(1, 6)]
REQUIRED_OPTION_FIELDS = {"option_1", "option_2"}


class PollForm(forms.Form):
    question = forms.CharField(
        label="Soru",
        min_length=5,
        max_length=140,
        strip=True,
        error_messages={
            "required": "Soru boş bırakılamaz.",
            "min_length": "Soru en az 5 karakter olmalı.",
            "max_length": "Soru en fazla 140 karakter olabilir.",
        },
    )
    option_1 = forms.CharField(
        label="Seçenek 1",
        max_length=60,
        strip=True,
        error_messages={
            "required": "Bu seçenek boş bırakılamaz.",
            "max_length": "Seçenek en fazla 60 karakter olabilir.",
        },
    )
    option_2 = forms.CharField(
        label="Seçenek 2",
        max_length=60,
        strip=True,
        error_messages={
            "required": "Bu seçenek boş bırakılamaz.",
            "max_length": "Seçenek en fazla 60 karakter olabilir.",
        },
    )
    option_3 = forms.CharField(
        label="Seçenek 3",
        max_length=60,
        strip=True,
        required=False,
        error_messages={"max_length": "Seçenek en fazla 60 karakter olabilir."},
    )
    option_4 = forms.CharField(
        label="Seçenek 4",
        max_length=60,
        strip=True,
        required=False,
        error_messages={"max_length": "Seçenek en fazla 60 karakter olabilir."},
    )
    option_5 = forms.CharField(
        label="Seçenek 5",
        max_length=60,
        strip=True,
        required=False,
        error_messages={"max_length": "Seçenek en fazla 60 karakter olabilir."},
    )

    def clean(self):
        cleaned = super().clean()

        # Formda olmayan fazladan seçenek alanları (ör. option_6) doğrudan POST ile gelirse reddedilir.
        for key, value in self.data.items():
            if key.startswith("option_") and key not in OPTION_FIELDS and value.strip():
                self.add_error(None, "En fazla 5 seçenek olabilir.")
                break

        options = [cleaned[field] for field in OPTION_FIELDS if cleaned.get(field)]
        if len({option.casefold() for option in options}) != len(options):
            self.add_error(None, "Aynı seçenek birden fazla kez yazılmış.")

        cleaned["options"] = options
        return cleaned