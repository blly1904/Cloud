# -*- coding: utf-8 -*-
"""
服务健康模块 - 数据模型

包含：
- Service: HTTP 服务模型
- ServiceHealthLog: 健康检查日志
- ServiceHealthStats: 健康率统计
"""
import secrets
import hashlib
from django.db import models
from django.utils import timezone
from v1.models.base import TimestampModel, STATUS_CHOICES

# 环境选择
ENVIRONMENT_CHOICES = [
    ("dev", "开发环境"),
    ("test", "测试环境"),
    ("prod", "生产环境"),
]


class ServiceTeam(TimestampModel):
    """负责团队"""

    name = models.CharField("团队名称", max_length=100, unique=True)
    code = models.CharField("团队代码", max_length=50, unique=True)
    description = models.TextField("描述", blank=True)
    contact_email = models.EmailField("联系邮箱", blank=True)
    contact_phone = models.CharField("联系电话", max_length=50, blank=True)
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="active")

    class Meta:
        db_table = "service_team"
        ordering = ["id"]
        verbose_name = "负责团队"
        verbose_name_plural = "负责团队"

    def __str__(self):
        return f"{self.name} ({self.code})"


class Service(TimestampModel):
    """HTTP 服务模型"""

    name = models.CharField("服务名称", max_length=128)
    code = models.CharField("服务代码", max_length=64, unique=True)
    url = models.URLField("服务地址", max_length=500)
    health_check_path = models.CharField(
        "健康检查路径", max_length=255, default="/health", help_text="如 /health 或 /api/status"
    )

    environment = models.CharField(
        "环境", max_length=20, choices=ENVIRONMENT_CHOICES, db_index=True
    )
    team = models.ForeignKey(
        ServiceTeam,
        on_delete=models.PROTECT,
        related_name="services",
        verbose_name="负责团队",
        null=True,
        blank=True,
    )

    # Token 相关（加密存储）
    encrypted_token = models.CharField(
        "加密Token", max_length=255, blank=True, help_text="Fernet 加密存储"
    )
    token_created_at = models.DateTimeField("Token创建时间", null=True, blank=True)
    token_last_reset_at = models.DateTimeField("Token上次重置时间", null=True, blank=True)

    # 健康状态
    status = models.CharField("状态", max_length=20, choices=STATUS_CHOICES, default="active")
    last_check_time = models.DateTimeField("最后检查时间", null=True, blank=True)
    last_check_status = models.CharField(
        "最后检查状态",
        max_length=20,
        choices=[
            ("healthy", "健康"),
            ("unhealthy", "不健康"),
            ("unknown", "未知"),
        ],
        null=True,
        blank=True,
    )
    last_check_response_time = models.IntegerField(
        "最后响应时间(ms)", null=True, blank=True
    )

    description = models.TextField("描述", blank=True)
    timeout_seconds = models.IntegerField("超时时间(秒)", default=10)
    expected_status_codes = models.JSONField(
        "期望状态码",
        default=list,
        blank=True,
        help_text="如 [200, 201, 204]，空列表表示接受2xx",
    )

    # 多组织支持
    tenant = models.ForeignKey(
        "Tenant",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="health_services",
        verbose_name="所属组织",
    )

    class Meta:
        db_table = "service_health"
        ordering = ["-id"]
        verbose_name = "HTTP服务"
        verbose_name_plural = "HTTP服务"
        indexes = [
            models.Index(fields=["environment", "status"]),
            models.Index(fields=["team", "status"]),
            models.Index(fields=["tenant", "status"]),
            models.Index(fields=["last_check_status"]),
        ]
        unique_together = [["code", "tenant"]]

    def __str__(self):
        return f"{self.name} ({self.environment})"

    def generate_token(self) -> str:
        """生成新的 Token"""
        return secrets.token_urlsafe(32)

    def set_token(self, token: str):
        """设置并加密 Token"""
        from v1.core.crypto import FernetEncryptor

        self.encrypted_token = FernetEncryptor.encrypt(token)
        self.token_created_at = timezone.now()
        self.token_last_reset_at = timezone.now()
        self.save(update_fields=["encrypted_token", "token_created_at", "token_last_reset_at", "updated_at"])

    def get_token(self) -> str:
        """解密获取 Token"""
        from v1.core.crypto import FernetEncryptor

        if not self.encrypted_token:
            return ""
        return FernetEncryptor.decrypt(self.encrypted_token)

    def get_token_hash(self) -> str:
        """获取 Token 的哈希值（用于比对）"""
        token = self.get_token()
        return hashlib.sha256(token.encode()).hexdigest()


class ServiceHealthLog(TimestampModel):
    """健康检查日志"""

    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name="health_logs",
        verbose_name="服务",
    )

    status_code = models.IntegerField("HTTP状态码", null=True, blank=True)
    is_healthy = models.BooleanField("是否健康", default=False)
    response_time_ms = models.IntegerField("响应时间(ms)", null=True, blank=True)
    error_message = models.TextField("错误信息", blank=True)
    response_body_preview = models.TextField(
        "响应体预览", blank=True, help_text="前500字符"
    )

    checked_at = models.DateTimeField("检查时间", db_index=True)

    class Meta:
        db_table = "service_health_log"
        ordering = ["-checked_at"]
        verbose_name = "健康检查日志"
        verbose_name_plural = "健康检查日志"
        indexes = [
            models.Index(fields=["service", "-checked_at"]),
            models.Index(fields=["service", "is_healthy", "-checked_at"]),
            models.Index(fields=["checked_at"]),
        ]

    def __str__(self):
        status = "✓" if self.is_healthy else "✗"
        return f"{self.service.name} {status} ({self.status_code}) @ {self.checked_at}"


class ServiceHealthStats(TimestampModel):
    """健康率统计（每天按环境和团队维度统计）"""

    service = models.ForeignKey(
        Service,
        on_delete=models.CASCADE,
        related_name="health_stats",
        verbose_name="服务",
    )
    environment = models.CharField(
        "环境", max_length=20, choices=ENVIRONMENT_CHOICES, db_index=True
    )
    team = models.ForeignKey(
        ServiceTeam,
        on_delete=models.CASCADE,
        related_name="health_stats",
        verbose_name="负责团队",
        null=True,
        blank=True,
    )

    stats_date = models.DateField("统计日期", db_index=True)
    total_checks = models.IntegerField("总巡检次数", default=0)
    successful_checks = models.IntegerField("成功次数", default=0)
    failed_checks = models.IntegerField("失败次数", default=0)
    health_rate = models.DecimalField(
        "健康率(%)", max_digits=5, decimal_places=2, default=0
    )
    avg_response_time_ms = models.DecimalField(
        "平均响应时间(ms)", max_digits=10, decimal_places=2, default=0
    )

    # 多组织支持
    tenant = models.ForeignKey(
        "Tenant",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="health_stats",
        verbose_name="所属组织",
    )

    class Meta:
        db_table = "service_health_stats"
        ordering = ["-stats_date"]
        verbose_name = "健康率统计"
        verbose_name_plural = "健康率统计"
        indexes = [
            models.Index(fields=["environment", "stats_date"]),
            models.Index(fields=["team", "stats_date"]),
            models.Index(fields=["tenant", "stats_date"]),
            models.Index(fields=["service", "stats_date"]),
        ]
        unique_together = [["service", "stats_date"]]

    def __str__(self):
        return f"{self.service.name} - {self.stats_date}: {self.health_rate}%"

    def calculate_health_rate(self):
        """计算健康率"""
        if self.total_checks == 0:
            self.health_rate = 0
        else:
            self.health_rate = round(
                (self.successful_checks / self.total_checks) * 100, 2
            )
        return self.health_rate
