from django.db import models


class BMIRecord(models.Model):
    name = models.CharField(max_length=100, blank=True)
    weight_kg = models.FloatField()
    height_m = models.FloatField()
    bmi = models.FloatField()
    phone = models.CharField(max_length=20, blank=True, null=True)
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[('Homme', 'Homme'), ('Femme', 'Femme')], blank=True, null=True)
    blood_pressure = models.CharField(max_length=20, blank=True, null=True)
    glucose = models.FloatField(null=True, blank=True, help_text="Glycémie en mg/dL")
    is_fasting = models.BooleanField(default=False)
    recommendations = models.TextField(blank=True, null=True)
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

    def get_recommendation(self) -> list[str]:
        """Génère des recommandations basées sur les paramètres de santé."""
        recommendations = []

        # Recommandations basées sur l'IMC
        if self.bmi < 18.5:
            recommendations.append("Votre IMC indique une insuffisance pondérale. Il est conseillé de consulter un nutritionniste pour un régime adapté.")
        elif self.bmi >= 25:
            recommendations.append("Votre IMC est élevé. Une activité physique régulière et une alimentation équilibrée sont recommandées.")

        # Recommandations basées sur la glycémie (en mg/dL)
        if self.glucose is not None:
            # Valeurs de référence en mg/dL (à jeun vs non à jeun)
            limit = 126 if self.is_fasting else 200
            if self.glucose > limit:
                state = "à jeun" if self.is_fasting else "non à jeun"
                recommendations.append(f"Votre glycémie ({self.glucose} mg/dL {state}) semble élevée. Consultez un médecin pour vérifier un risque de diabète.")

        # Recommandations basées sur la tension (format attendu "12/8" ou "120/80")
        if self.blood_pressure:
            try:
                parts = self.blood_pressure.replace('/', ' ').replace('-', ' ').split()
                if len(parts) >= 2:
                    sys = float(parts[0])
                    dia = float(parts[1])
                    # Normalisation si saisie en cmHg (ex: 12) vs mmHg (ex: 120)
                    if sys < 30: sys *= 10
                    if dia < 30: dia *= 10
                    
                    if sys >= 140 or dia >= 90:
                        recommendations.append(f"Votre tension artérielle ({self.blood_pressure}) est supérieure à la normale (140/90 mmHg). Surveillez-la et parlez-en à votre médecin.")
            except ValueError:
                pass # Format non reconnu, pas de recommandation

        if not recommendations:
            recommendations.append("Vos indicateurs semblent normaux. Continuez à maintenir de bonnes habitudes de vie !")

        return recommendations
