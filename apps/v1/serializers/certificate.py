"""
域名与SSL证书序列化器
"""
from rest_framework import serializers
from v1.models.domain import BusinessLine, Domain
from v1.models.certificate import Certificate, CertificateStats
from v1.core.crypto import CertificateKeyManager


class BusinessLineSerializer(serializers.ModelSerializer):
    """业务线序列化器"""

    class Meta:
        model = BusinessLine
        fields = [
            "id",
            "name",
            "code",
            "description",
            "status",
            "created_by",
            "updated_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by", "updated_by", "created_at", "updated_at"]


class DomainSerializer(serializers.ModelSerializer):
    """域名序列化器"""
    business_line_name = serializers.CharField(source="business_line.name", read_only=True)

    class Meta:
        model = Domain
        fields = [
            "id",
            "domain",
            "business_line",
            "business_line_name",
            "domain_type",
            "is_https_enabled",
            "description",
            "status",
            "created_by",
            "updated_by",
            "last_check_time",
            "last_check_status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by", "updated_by", "created_at", "updated_at", "last_check_time", "last_check_status"]


class DomainSimpleSerializer(serializers.ModelSerializer):
    """域名简化序列化器（用于下拉选择）"""

    class Meta:
        model = Domain
        fields = ["id", "domain", "business_line"]


class CertificateSerializer(serializers.ModelSerializer):
    """证书序列化器"""
    domain_name = serializers.CharField(source="domain.domain", read_only=True)
    business_line_name = serializers.CharField(source="business_line.name", read_only=True)
    days_until_expiry = serializers.IntegerField(read_only=True)
    expiry_tier = serializers.CharField(read_only=True)
    cert_content = serializers.CharField(read_only=True)

    class Meta:
        model = Certificate
        fields = [
            "id",
            "domain",
            "domain_name",
            "business_line",
            "business_line_name",
            "cert_type",
            "issuer",
            "not_before",
            "not_after",
            "cert_content",
            "cert_serial",
            "days_until_expiry",
            "expiry_tier",
            "status",
            "auto_renew",
            "subject_alternate_names",
            "last_verify_time",
            "last_verify_result",
            "created_by",
            "updated_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "issuer",
            "not_before",
            "not_after",
            "cert_serial",
            "days_until_expiry",
            "expiry_tier",
            "cert_content",
            "created_by",
            "updated_by",
            "created_at",
            "updated_at",
        ]


class CertificateCreateSerializer(serializers.Serializer):
    """证书创建序列化器"""
    domain_id = serializers.IntegerField()
    cert_type = serializers.ChoiceField(choices=Certificate.cert_type.field.choices)
    cert_file = serializers.FileField()
    private_key_file = serializers.FileField()
    auto_renew = serializers.BooleanField(default=False)

    def to_representation(self, instance):
        """返回时使用 CertificateSerializer"""
        return CertificateSerializer(instance).data

    def validate(self, attrs):
        from cryptography import x509
        from cryptography.hazmat.backends import default_backend

        # 解析证书文件
        cert_content = attrs["cert_file"].read().decode("utf-8")
        private_key = attrs["private_key_file"].read().decode("utf-8")

        try:
            cert = x509.load_pem_x509_certificate(cert_content.encode(), default_backend())

            attrs["cert_content"] = cert_content
            attrs["cert_serial"] = str(cert.serial_number)
            attrs["not_before"] = cert.not_valid_before_utc
            attrs["not_after"] = cert.not_valid_after_utc
            attrs["issuer"] = cert.issuer.rfc4514_string()

            # 提取 SAN
            try:
                san_ext = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName)
                attrs["subject_alternate_names"] = san_ext.value.get_values_for_type(x509.DNSName)
            except Exception:
                attrs["subject_alternate_names"] = []

        except Exception as e:
            raise serializers.ValidationError(f"证书解析失败: {str(e)}")

        # 加密私钥
        encrypted_key, key_hash = CertificateKeyManager.encrypt_private_key(private_key)
        attrs["encrypted_private_key"] = encrypted_key
        attrs["private_key_hash"] = key_hash

        return attrs

    def create(self, validated_data):
        domain = Domain.objects.get(id=validated_data["domain_id"])

        cert = Certificate.objects.create(
            domain=domain,
            business_line=domain.business_line,
            cert_type=validated_data["cert_type"],
            cert_content=validated_data["cert_content"],
            cert_serial=validated_data["cert_serial"],
            not_before=validated_data["not_before"],
            not_after=validated_data["not_after"],
            issuer=validated_data["issuer"],
            encrypted_private_key=validated_data["encrypted_private_key"],
            private_key_hash=validated_data["private_key_hash"],
            auto_renew=validated_data["auto_renew"],
            subject_alternate_names=validated_data.get("subject_alternate_names", []),
        )
        return cert


class CertificatePrivateKeySerializer(serializers.Serializer):
    """私钥序列化器"""
    private_key = serializers.CharField(read_only=True)


class CertificateStatsSerializer(serializers.ModelSerializer):
    """证书统计序列化器"""
    business_line_name = serializers.CharField(source="business_line.name", read_only=True)

    class Meta:
        model = CertificateStats
        fields = [
            "id",
            "business_line",
            "business_line_name",
            "stat_date",
            "tier_7_count",
            "tier_30_count",
            "tier_90_count",
            "tier_other_count",
            "total_count",
            "created_by",
            "updated_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_by", "updated_by", "created_at", "updated_at"]


class CertificateCheckResultSerializer(serializers.Serializer):
    """证书检测结果序列化器"""
    domain = serializers.CharField()
    port = serializers.IntegerField()
    reachable = serializers.BooleanField()
    valid = serializers.BooleanField()
    chain_valid = serializers.BooleanField(allow_null=True)
    days_until_expiry = serializers.IntegerField(allow_null=True)
    issuer = serializers.CharField(allow_null=True)
    serial_number = serializers.CharField(allow_null=True)
    subject = serializers.CharField(allow_null=True)
    san = serializers.ListField(child=serializers.CharField(), allow_null=True)
    not_before = serializers.CharField(allow_null=True)
    not_after = serializers.CharField(allow_null=True)
    error = serializers.CharField(allow_null=True)
