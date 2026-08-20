"""
数据库实例序列化器
"""
import secrets
import string

from rest_framework import serializers

from v1.core.crypto import CertificateKeyManager
from v1.models.instance import (
    InstanceDepartment,
    DatabaseCluster,
    DatabaseInstance,
    InstanceAccount,
    InstanceStats,
    InstanceProbeLog,
)


class InstanceDepartmentSerializer(serializers.ModelSerializer):
    """部门序列化器"""

    class Meta:
        model = InstanceDepartment
        fields = [
            "id",
            "name",
            "code",
            "parent",
            "description",
            "status",
            "created_by",
            "updated_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by", "updated_by", "created_at", "updated_at"]


class InstanceDepartmentSimpleSerializer(serializers.ModelSerializer):
    """部门简化序列化器（用于下拉选择）"""

    class Meta:
        model = InstanceDepartment
        fields = ["id", "name", "code"]


class DatabaseClusterSerializer(serializers.ModelSerializer):
    """数据库集群序列化器"""

    class Meta:
        model = DatabaseCluster
        fields = [
            "id",
            "name",
            "code",
            "cluster_type",
            "description",
            "status",
            "created_by",
            "updated_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by", "updated_by", "created_at", "updated_at"]


class DatabaseClusterSimpleSerializer(serializers.ModelSerializer):
    """集群简化序列化器"""

    class Meta:
        model = DatabaseCluster
        fields = ["id", "name", "code", "cluster_type"]


class DatabaseInstanceSerializer(serializers.ModelSerializer):
    """数据库实例序列化器"""
    cluster_name = serializers.CharField(source="cluster.name", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True)

    class Meta:
        model = DatabaseInstance
        fields = [
            "id",
            "cluster",
            "cluster_name",
            "department",
            "department_name",
            "name",
            "code",
            "db_type",
            "host",
            "port",
            "version",
            "status",
            "description",
            "is_active",
            "last_check_time",
            "last_check_result",
            "created_by",
            "updated_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_by",
            "updated_by",
            "created_at",
            "updated_at",
            "last_check_time",
            "last_check_result",
        ]


class DatabaseInstanceDetailSerializer(DatabaseInstanceSerializer):
    """数据库实例详情序列化器"""
    accounts_count = serializers.SerializerMethodField()

    class Meta(DatabaseInstanceSerializer.Meta):
        fields = DatabaseInstanceSerializer.Meta.fields + ["accounts_count"]

    def get_accounts_count(self, obj):
        return obj.accounts.filter(is_active=True).count()


class InstanceAccountSerializer(serializers.ModelSerializer):
    """实例账号序列化器"""
    instance_name = serializers.CharField(source="instance.name", read_only=True)
    show_password = serializers.SerializerMethodField()

    class Meta:
        model = InstanceAccount
        fields = [
            "id",
            "instance",
            "instance_name",
            "username",
            "description",
            "is_active",
            "last_rotation_time",
            "rotation_interval_hours",
            "show_password",
            "created_by",
            "updated_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "created_by",
            "updated_by",
            "created_at",
            "updated_at",
            "last_rotation_time",
            "show_password",
        ]
        extra_kwargs = {
            "encrypted_password": {"write_only": True},
            "password_hash": {"write_only": True},
        }

    def get_show_password(self, obj):
        return False


class InstanceAccountCreateSerializer(serializers.Serializer):
    """实例账号创建序列化器（带密码生成）"""
    instance_id = serializers.IntegerField()
    username = serializers.CharField(max_length=100)
    password = serializers.CharField(max_length=128, required=False, allow_blank=True)
    description = serializers.CharField(required=False, default="")
    rotation_interval_hours = serializers.IntegerField(default=12)

    def validate(self, attrs):
        password = attrs.get("password") or generate_random_password(32)
        attrs["password"] = password

        encrypted_password, password_hash = CertificateKeyManager.encrypt_private_key(password)
        attrs["encrypted_password"] = encrypted_password
        attrs["password_hash"] = password_hash

        return attrs

    def create(self, validated_data):
        from v1.models.instance import InstanceAccount
        from v1.models.instance import DatabaseInstance

        instance = DatabaseInstance.objects.get(id=validated_data["instance_id"])

        return InstanceAccount.objects.create(
            tenant=instance.tenant,
            instance=instance,
            username=validated_data["username"],
            encrypted_password=validated_data["encrypted_password"],
            password_hash=validated_data["password_hash"],
            description=validated_data.get("description", ""),
            rotation_interval_hours=validated_data.get("rotation_interval_hours", 12),
        )


class InstanceAccountPasswordSerializer(serializers.Serializer):
    """账号密码序列化器（解密后返回）"""
    instance_id = serializers.IntegerField()
    account_id = serializers.IntegerField()

    def get_password(self):
        account = InstanceAccount.objects.get(id=self.validated_data["account_id"])
        return CertificateKeyManager.decrypt_private_key(
            account.encrypted_password,
            account.password_hash,
        )


class InstanceProbeResultSerializer(serializers.Serializer):
    """端口探测结果序列化器"""
    instance_id = serializers.IntegerField()
    instance_name = serializers.CharField()
    host = serializers.CharField()
    port = serializers.IntegerField()
    is_reachable = serializers.BooleanField()
    response_time_ms = serializers.FloatField(allow_null=True)
    error_message = serializers.CharField(allow_blank=True)


class InstanceStatsSerializer(serializers.ModelSerializer):
    """实例统计序列化器"""
    department_name = serializers.CharField(source="department.name", read_only=True)
    cluster_name = serializers.CharField(source="cluster.name", read_only=True)

    class Meta:
        model = InstanceStats
        fields = [
            "id",
            "stat_date",
            "department",
            "department_name",
            "cluster",
            "cluster_name",
            "db_type",
            "total_count",
            "online_count",
            "offline_count",
            "error_count",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class InstanceProbeLogSerializer(serializers.ModelSerializer):
    """端口探测日志序列化器"""
    instance_name = serializers.CharField(source="instance.name", read_only=True)

    class Meta:
        model = InstanceProbeLog
        fields = [
            "id",
            "instance",
            "instance_name",
            "is_reachable",
            "response_time_ms",
            "error_message",
            "probe_method",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class InstanceStatsSummarySerializer(serializers.Serializer):
    """实例统计汇总序列化器"""
    total_instances = serializers.IntegerField()
    online_instances = serializers.IntegerField()
    offline_instances = serializers.IntegerField()
    error_instances = serializers.IntegerField()
    stats_by_department = serializers.ListField()
    stats_by_cluster = serializers.ListField()
    stats_by_type = serializers.ListField()


def generate_random_password(length: int = 32) -> str:
    """生成随机密码"""
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return "".join(secrets.choice(alphabet) for _ in range(length))
