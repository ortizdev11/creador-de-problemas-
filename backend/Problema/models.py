from django.db import models

# Create your models here.

#tabla de problemas:
class Problemas(models.Model):
    dificultad = models.CharField(max_length=20)
    contenido = models.JSONField()
    completada = models.BooleanField(default=False)
    creado = models.DateField(auto_now_add=True)

