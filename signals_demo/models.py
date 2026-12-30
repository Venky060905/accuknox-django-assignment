from django.db import models


class Order(models.Model):
    """The row written by the caller."""

    name = models.CharField(max_length=100)


class AuditLog(models.Model):
    """The row written by the signal receiver."""

    message = models.CharField(max_length=200)
