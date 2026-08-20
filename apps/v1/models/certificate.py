"""
SSL证书模型
"""
from django.db import models
from django.utils import timezone
from v1.models.base import TimestampModel

# 状态选择
STATUS_CHOICES = [
    ("active", "正常"),
    ("inactive", "禁用"),
]


class Certificate(TimestampModel):
    """SSL证书"""

    # 关联
    domain = models.ForeignKey(
        "Domain",
        on_delete=models.CASCADE,
        related_name="certificates",
        verbose_name="关联域名"
    )
    business_line = models.ForeignKey(
        "BusinessLine",
        on_delete=models.PROTECT,
        related_name="certificates",
        verbose_name="业务线"
    )

    # 证书信息
    cert_type = models.CharField(
        "证书类型",
        max_length=20,
        choices=[
            ("single", "单域名证书"),
            ("multi", "多域名证书"),
            ("wildcard", "通配符证书"),
        ],
        default="single"
    )
    issuer = models.CharField("颁发机构", max_length=255, blank=True)
    not_before = models.DateTimeField("生效时间")
    not_after = models.DateTimeField("过期时间")

    # 证书内容 (PEM 格式)
    cert_content = models.TextField("证书内容(PEM格式)")
    cert_serial = models.CharField("证书序列号", max_length=100, blank=True)

    # 私钥 (加密存储)
    encrypted_private_key = models.TextField("加密私钥")
    private_key_hash = models.CharField("私钥哈希", max_length=128, blank=True)

    # 状态
    status = models.CharField(
        "状态", max_length=20, choices=STATUS_CHOICES, default="active"
    )
    auto_renew = models.BooleanField("自动续签", default=False)
    renewal_reminder_sent = models.BooleanField("续签提醒已发送", default=False)

    # 备用域名
    subject_alternate_names = models.JSONField(
        "备用域名列表", default=list, blank=True
    )

    # 检测信息
    last_verify_time = models.DateTimeField("最后验证时间", null=True, blank=True)
    last_verify_result = models.CharField(
        "最后验证结果", max_length=20, null=True, blank=True
    )

    class Meta:
        db_table = "certificate"
        ordering = ["-id"]
        verbose_name = "SSL证书"
        verbose_name_plural = "SSL证书"
        indexes = [
            models.Index(fields=["domain", "status"]),
            models.Index(fields=["not_after"]),
            models.Index(fields=["business_line", "status"]),
        ]

    def __str__(self):
        return f"{self.domain.domain} ({self.not_after.strftime('%Y-%m-%d')})"

    @property
    def days_until_expiry(self) -> int:
        """证书剩余天数"""
        delta = self.not_after - timezone.now()
        return delta.days

    @property
    def expiry_tier(self) -> str:
        """过期时间分档"""
        days = self.days_until_expiry
        if days < 0:
            return "expired"
        elif days < 7:
            return "tier_7"
        elif days < 30:
            return "tier_30"
        elif days < 90:
            return "tier_90"
        else:
            return "tier_other"


class CertificateStats(TimestampModel):
    """证书统计"""
    business_line = models.ForeignKey(
        "BusinessLine",
        on_delete=models.CASCADE,
        related_name="cert_stats",
        verbose_name="业务线"
    )
    stat_date = models.DateField("统计日期")
    tier_7_count = models.IntegerField("<7天证书数", default=0)
    tier_30_count = models.IntegerField("<30天证书数", default=0)
    tier_90_count = models.IntegerField("<90天证书数", default=0)
    tier_other_count = models.IntegerField("其他证书数", default=0)
    total_count = models.IntegerField("总证书数", default=0)

    class Meta:
        db_table = "certificate_stats"
        ordering = ["-stat_date"]
        unique_together = ["business_line", "stat_date"]
        verbose_name = "证书统计"
        verbose_name_plural = "证书统计"

    def __str__(self):
        return f"{self.business_line.name} - {self.stat_date}"


class CertificateOperationLog(TimestampModel):
    """证书操作日志"""
    certificate = models.ForeignKey(
        Certificate,
        on_delete=models.CASCADE,
        related_name="operation_logs",
        verbose_name="证书"
    )
    operation_type = models.CharField(
        "操作类型",
        max_length=20,
        choices=[
            ("create", "创建"),
            ("renew", "续签"),
            ("verify", "验证"),
            ("update", "更新"),
            ("delete", "删除"),
        ]
    )
    operator = models.ForeignKey(
        "Account",
        on_delete=models.SET_NULL,
        null=True,
        related_name="cert_operations",
        verbose_name="操作人"
    )
    detail = models.JSONField("操作详情", default=dict)

    class Meta:
        db_table = "certificate_operation_log"
        ordering = ["-id"]
        verbose_name = "证书操作日志"
        verbose_name_plural = "证书操作日志"

    def __str__(self):
        return f"{self.certificate} - {self.operation_type}"
