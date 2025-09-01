from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, Permission, Group


class UserManage(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.is_activate = True
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser):
    group = models.ManyToManyField(
        Group,
        related_name='custom_user_set',
        blank=True,
        help_text='Группы',
        related_query_name='custom_user',
    )
    user_permission = models.ManyToManyField(
        Permission,
        related_name='custom_user_set',
        blank=True,
        help_text='Права доступа пользователя',
        verbose_name='Права',
        related_query_name='custom_user',
    )
    # first_name = models.CharField(max_length=150)
    # last_name = models.CharField(max_length=150)
    # middle_name = models.CharField(max_length=150, blank=True)
    # email = models.Field(unique=True)
    # is_active = models.BooleanField(default=True)
    # is_staff = models.BooleanField(default=False)
    # data_joined = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FILED = []

    objects = UserManage()

    def soft_delete(self):
        self.is_active = False
        self.save()

    def __str__(self):
        return self.email


class Role(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    def __str___(self):
        return self.name

class Resource(models.Model):
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class RolePermission(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE)
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE)
    can_perform = models.BooleanField(default=True)

    class Meta:
        unique_together = ('role', 'permission', 'resource')

    def __str__(self):
        return f"{self.role} - {self.permission} on {self.resource}"


class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_role")
    role = models.ForeignKey(Role, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'role')

    def __str__(self):
        return f"{self.user} as {self.role}"