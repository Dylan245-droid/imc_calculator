from django.db import models


class BMIRecord(models.Model):
    name = models.CharField(max_length=100, blank=True)
    weight_kg = models.FloatField()
    height_m = models.FloatField()
    bmi = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        if self.name:
            return f"{self.name} - IMC {self.bmi:.1f}"
        return f"IMC {self.bmi:.1f}"

    @property
    def bmi_category(self) -> str:
        """Retourne une catégorie lisible à partir de la valeur d'IMC."""
        bmi = self.bmi
        if bmi < 18.5:
            return "Insuffisance pondérale"
        if bmi < 25:
            return "Corpulence normale"
        if bmi < 30:
            return "Surpoids"
        if bmi < 35:
            return "Obésité modérée"
        if bmi < 40:
            return "Obésité sévère"
        return "Obésité morbide"

    @property
    def bmi_severity_class(self) -> str:
        """Classe CSS associée à la catégorie d'IMC."""
        bmi = self.bmi
        if bmi < 18.5:
            return "bmi-low"
        if bmi < 25:
            return "bmi-normal"
        if bmi < 30:
            return "bmi-overweight"
        if bmi < 35:
            return "bmi-obesity1"
        if bmi < 40:
            return "bmi-obesity2"
        return "bmi-obesity3"
