import re
import uuid
from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Draft:
    binding: str
    amount: float | None = None
    months: int | None = None
    confirmation: str | None = None

    def update(self, amount, months):
        if self.confirmation:
            return "Confirmez avec le bouton ou utilisez /cancel."
        if amount is not None:
            n = Decimal(str(amount))
            if not n.is_finite() or not 0 < n < 10**13 or n.as_tuple().exponent < -2:
                return "Montant incorrect. Indiquez un montant positif en DH."
            self.amount = float(n)
        if months is not None:
            if type(months) is not int or not 0 < months <= 2147483647:
                return "Indiquez une durée entière positive en mois."
            self.months = months
        if not self.amount:
            return "Quel montant souhaitez-vous en DH ?"
        if not self.months:
            return "Sur combien de mois ?"
        self.confirmation = str(uuid.uuid4())
        return f"Crédit de {self.amount:.2f} DH sur {self.months} mois. Confirmez-vous ?"

    def confirmed(self, binding, key):
        return bool(key and self.binding == binding and key == self.confirmation)


def sanitize(text):
    # Seuls des mots bancaires autorisés et des quantités courtes quittent le bot.
    words = set("bonjour je veux souhaite demander crédit credit de dh dirhams sur pour mois ans an bghit dyal chher chhor montant durée duree un statut suivi mes demandes dossier".split())
    tokens = re.findall(r"[a-zéè]+|[+-]?\d+(?:[.,]\d+)?", text.lower())
    return " ".join(t for t in tokens if t in words or
                    re.fullmatch(r"[+-]?\d{1,7}(?:[.,]\d{1,2})?", t))[:250]