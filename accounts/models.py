# accounts/models.py
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

class Role(models.Model):
    ROLE_CHOICES = (
        ('customer', 'Customer'),
        ('manager', 'Manager'),
        ('shopkeeper', 'Shop Keeper'),
        ('admin', 'System Admin'),
    )
    
    name = models.CharField(max_length=20, choices=ROLE_CHOICES, unique=True)
    permissions = models.ManyToManyField(
        Permission,
        verbose_name=_('permissions'),
        blank=True,
        related_name='role_permissions'
    )
    
    class Meta:
        verbose_name = _('role')
        verbose_name_plural = _('roles')
    
    def __str__(self):
        return self.get_name_display()

class User(AbstractUser):
    email = models.EmailField(_('email address'), unique=True)
    phone_number = models.CharField(_('phone number'), max_length=20, unique=True)
    address = models.TextField(_('address'), blank=True, null=True)
    profile_image = models.ImageField(
        _('profile image'),
        upload_to='profiles/',
        blank=True,
        null=True
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('role')
    )
    
    REQUIRED_FIELDS = ['email', 'phone_number']
    
    class Meta:
        verbose_name = _('user')
        verbose_name_plural = _('users')
    
    def save(self, *args, **kwargs):
        if not self.role:
            customer_role, created = Role.objects.get_or_create(name="customer")
            self.role = customer_role
        
        if not self.pk:  # Only for new users
            super().save(*args, **kwargs)
            if self.role:
                self.groups.clear()
                group, created = Group.objects.get_or_create(name=self.role.name)
                self.groups.add(group)
        else:
            super().save(*args, **kwargs)
    
    def get_dashboard_url(self):
        if self.role.name == "customer":
            return reverse("accounts:customer-dashboard")
        elif self.role.name == "manager":
            return reverse("accounts:manager-dashboard")
        elif self.role.name == "shopkeeper":
            return reverse("accounts:shopkeeper-dashboard")
        elif self.role.name == "admin":
            return reverse("accounts:admin-dashboard")
        else:
            return reverse("accounts:access-denied")
    
    def __str__(self):
        return f"{self.username} ({self.role})"
    
    @property
    def profile_image_url(self):
        if self.profile_image:
            return self.profile_image.url
        return '/static/images/default-profile.png'