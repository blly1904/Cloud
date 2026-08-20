"""
数据库实例管理模型
包含实例、集群、部门、账号等模型
"""
from django.db import models

from v1.models.base import TimestampModel
from v1.models.tenant import Tenant


class InstanceDepartment(TimestampModel):
    """
    部门模型
    用于按部门维度统计实例数量
    """
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="instance_departments",
        verbose_name="所属组织",
    )
    name = models.CharField("部门名称", max_length=100)
    code = models.CharField("部门编码", max_length=50, unique=True)
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="children",
        verbose_name="上级部门",
    )
    description = models.TextField("描述", blank=True, default="")
    status = models.BooleanField("状态", default=True)

    class Meta:
        db_table = "instance_department"
        verbose_name = "部门"
        verbose_name_plural = verbose_name
        ordering = ["code"]
        unique_together = [["tenant", "code"]]

    def __str__(self):
        return self.name


class DatabaseCluster(TimestampModel):
    """
    数据库集群模型
    用于按集群维度统计实例数量
    """
    CLUSTER_TYPE_CHOICES = [
        ("standalone", "单机"),
        ("master_slave", "主从"),
        ("read_write_split", "读写分离"),
        ("distributed", "分布式"),
        ("mha", "MHA高可用"),
        ("mgr", "MySQL MGR"),
    ]

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="database_clusters",
        verbose_name="所属组织",
    )
    name = models.CharField("集群名称", max_length=100)
    code = models.CharField("集群编码", max_length=50, unique=True)
    cluster_type = models.CharField(
        "集群类型", max_length=20, choices=CLUSTER_TYPE_CHOICES, default="standalone"
    )
    description = models.TextField("描述", blank=True, default="")
    status = models.BooleanField("状态", default=True)

    class Meta:
        db_table = "database_cluster"
        verbose_name = "数据库集群"
        verbose_name_plural = verbose_name
        ordering = ["code"]

    def __str__(self):
        return self.name


class DatabaseInstance(TimestampModel):
    """
    数据库实例模型
    维护企业内部的各种数据库实例
    """
    DB_TYPE_CHOICES = [
        ("mysql", "MySQL"),
        ("postgresql", "PostgreSQL"),
        ("mongodb", "MongoDB"),
        ("redis", "Redis"),
        ("elasticsearch", "Elasticsearch"),
        ("oracle", "Oracle"),
        ("sqlserver", "SQL Server"),
    ]

    STATUS_CHOICES = [
        ("online", "在线"),
        ("offline", "离线"),
        ("maintenance", "维护中"),
        ("error", "故障"),
    ]

    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="database_instances",
        verbose_name="所属组织",
    )
    cluster = models.ForeignKey(
        DatabaseCluster,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="instances",
        verbose_name="所属集群",
    )
    department = models.ForeignKey(
        InstanceDepartment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="instances",
        verbose_name="所属部门",
    )
    name = models.CharField("实例名称", max_length=100)
    code = models.CharField("实例编码", max_length=50)
    db_type = models.CharField(
        "数据库类型", max_length=20, choices=DB_TYPE_CHOICES, default="mysql"
    )
    host = models.CharField("主机地址", max_length=255)
    port = models.IntegerField("端口", default=3306)
    version = models.CharField("版本", max_length=50, blank=True, default="")
    status = models.CharField(
        "状态", max_length=20, choices=STATUS_CHOICES, default="online"
    )
    description = models.TextField("描述", blank=True, default="")
    is_active = models.BooleanField("是否启用", default=True)
    last_check_time = models.DateTimeField("最后探测时间", null=True, blank=True)
    last_check_result = models.CharField("探测结果", max_length=20, blank=True, default="")

    class Meta:
        db_table = "database_instance"
        verbose_name = "数据库实例"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]
        unique_together = [["tenant", "code"]]

    def __str__(self):
        return f"{self.name} ({self.host}:{self.port})"


class InstanceAccount(TimestampModel):
    """
    数据库实例账号模型
    维护每个实例的账号密码，支持加密存储
    """
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="instance_accounts",
        verbose_name="所属组织",
    )
    instance = models.ForeignKey(
        DatabaseInstance,
        on_delete=models.CASCADE,
        related_name="accounts",
        verbose_name="所属实例",
    )
    username = models.CharField("用户名", max_length=100)
    encrypted_password = models.CharField("加密后的密码", max_length=512)
    password_hash = models.CharField("密码哈希", max_length=128)
    description = models.TextField("描述", blank=True, default="")
    is_active = models.BooleanField("是否启用", default=True)
    last_rotation_time = models.DateTimeField("最后轮换时间", null=True, blank=True)
    rotation_interval_hours = models.IntegerField("轮换间隔(小时)", default=12)

    class Meta:
        db_table = "instance_account"
        verbose_name = "实例账号"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]
        unique_together = [["instance", "username"]]

    def __str__(self):
        return f"{self.username}@{self.instance}"


class InstanceStats(TimestampModel):
    """
    实例统计模型
    按部门和集群维度统计实例数量
    """
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="instance_stats",
        verbose_name="所属组织",
    )
    stat_date = models.DateField("统计日期")
    department = models.ForeignKey(
        InstanceDepartment,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="stats",
        verbose_name="部门",
    )
    cluster = models.ForeignKey(
        DatabaseCluster,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="stats",
        verbose_name="集群",
    )
    db_type = models.CharField("数据库类型", max_length=20, blank=True, default="")
    total_count = models.IntegerField("总数量", default=0)
    online_count = models.IntegerField("在线数量", default=0)
    offline_count = models.IntegerField("离线数量", default=0)
    error_count = models.IntegerField("故障数量", default=0)

    class Meta:
        db_table = "instance_stats"
        verbose_name = "实例统计"
        verbose_name_plural = verbose_name
        ordering = ["-stat_date", "-created_at"]
        unique_together = [["tenant", "stat_date", "department", "cluster", "db_type"]]
        indexes = [
            models.Index(fields=["tenant", "stat_date"]),
            models.Index(fields=["department"]),
            models.Index(fields=["cluster"]),
        ]

    def __str__(self):
        return f"{self.stat_date} - {self.department or '全部门'}/{self.cluster or '全集群'}"


class InstanceProbeLog(TimestampModel):
    """
    端口探测日志
    记录每次探测的时间、结果等信息
    """
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name="probe_logs",
        verbose_name="所属组织",
    )
    instance = models.ForeignKey(
        DatabaseInstance,
        on_delete=models.CASCADE,
        related_name="probe_logs",
        verbose_name="实例",
    )
    is_reachable = models.BooleanField("是否可达", default=False)
    response_time_ms = models.FloatField("响应时间(ms)", null=True, blank=True)
    error_message = models.CharField("错误信息", max_length=512, blank=True, default="")
    probe_method = models.CharField("探测方式", max_length=20, default="tcp")

    class Meta:
        db_table = "instance_probe_log"
        verbose_name = "端口探测日志"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["instance", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.instance} - {self.is_reachable}"
