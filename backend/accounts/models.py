from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class User(AbstractUser):
    class Role(models.TextChoices):
        USER = "base", "Reader"
        LIB = "lib", "Librarian"
        ADMIN = "admin", "Administrator"
    
    keycloak_sub = models.CharField(max_length=255,
                                    unique=True,
                                    null=True,
                                    blank=True)
    role = models.CharField(max_length=len("admin"),
                            choices=Role.choices,
                            default=Role.USER)