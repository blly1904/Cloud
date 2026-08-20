"""
业务线与域名模型
"""
from django.db import models
from v1.models.base import TimestampModel

# 状态选择
STATUS_CHOICES = [
    ("active", "正常"),
    ("inactive", "禁用"),
]


class BusinessLine(TimestampModel):
    """业务线"""
    name = models.CharField("业务线名称", max_length=100, unique=True)
    code = models.CharField("业务线代码", max_length=50, unique=True)
    description = models.TextField("描述", blank=True)
    status = models.CharField(
        "状态", max_length=20, choices=STATUS_CHOICES, default="active"
    )

    class Meta:
        db_table = "business_line"
        ordering = ["id"]
        verbose_name = "业务线"
        verbose_name_plural = "业务线"

    def __str__(self):
        return f"{self.name} ({self.code})"


class Domain(TimestampModel):
    """域名"""
    domain = models.CharField("域名", max_length=255, unique=True)
    business_line = models.ForeignKey(
        BusinessLine,
        on_delete=models.PROTECT,
        related_name="domains",
        verbose_name="业务线"
    )
    domain_type = models.CharField(
        "域名类型",
        max_length=20,
        choices=[
            ("primary", "主域名"),
            ("subdomain", "子域名"),
            ("wildcard", "泛域名"),
        ],
        default="primary"
    )
    is_https_enabled = models.BooleanField("启用HTTPS", default=True)
    description = models.TextField("描述", blank=True)
    status = models.CharField(
        "状态", max_length=20, choices=STATUS_CHOICES, default="active"
    )
    last_check_time = models.DateTimeField("最后检测时间", null=True, blank=True)
    last_check_status = models.CharField(
        "最后检测状态",
        max_length=20,
        choices=[
            ("valid", "有效"),
            ("invalid", "无效"),
            ("expired", "过期"),
            ("unreachable", "不可达"),
        ],
        null=True, blank=True
    )

    class Meta:
        db_table = "domain"
        ordering = ["-id"]
        verbose_name = "域名"
        verbose_name_plural = "域名"
        indexes = [
            models.Index(fields=["domain"]),
            models.Index(fields=["business_line", "status"]),
        ]

    def __str__(self):
        return self.domain
