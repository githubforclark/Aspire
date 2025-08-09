from django.db import models
from django.contrib.auth.models import AbstractUser

class UserProfile(AbstractUser):
    nickname = models.CharField(max_length=50, blank=True, null=True, verbose_name="昵称")

    # ✨ 核心修正：为冲突的字段提供唯一的 related_name ✨
    # 这就像是为我们的自定义用户模型，起了两个不会与标准用户模型混淆的“代号”。
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to. A user will get all permissions granted to each of their groups.',
        related_name="user_profile_set", # <--- 新的、唯一的代号
        related_query_name="user",
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name="user_profile_set", # <--- 新的、唯一的代号
        related_query_name="user",
    )

    class Meta(AbstractUser.Meta):
        verbose_name = "用户配置"
        verbose_name_plural = verbose_name
        db_table = 'users_userprofile'

    def __str__(self):
        return self.username
