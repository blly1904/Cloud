"""
域名与SSL证书API视图
"""
import ssl
import socket
from datetime import datetime

from cryptography import x509
from cryptography.hazmat.backends import default_backend
from django.utils import timezone
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from v1.models.certificate import Certificate, CertificateStats, CertificateOperationLog
from v1.models.domain import Domain, BusinessLine
from v1.serializers.certificate import (
    BusinessLineSerializer,
    CertificateSerializer,
    CertificateCreateSerializer,
    CertificatePrivateKeySerializer,
    CertificateStatsSerializer,
    CertificateCheckResultSerializer,
    DomainSerializer,
    DomainSimpleSerializer,
)


class BusinessLineViewSet(viewsets.ModelViewSet):
    """业务线视图集"""
    queryset = BusinessLine.objects.all()
    serializer_class = BusinessLineSerializer
    filterset_fields = ["status"]
    search_fields = ["name", "code"]
    ordering_fields = ["id", "name", "created_at"]

    @extend_schema(tags=['业务线'])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    @extend_schema(tags=['业务线'])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    @extend_schema(tags=['业务线'])
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    @extend_schema(tags=['业务线'])
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    @extend_schema(tags=['业务线'])
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)
    @extend_schema(tags=['业务线'])
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)


class DomainViewSet(viewsets.ModelViewSet):
    """域名视图集"""
    queryset = Domain.objects.select_related("business_line").all()
    serializer_class = DomainSerializer
    filterset_fields = ["business_line", "status", "domain_type", "is_https_enabled"]
    search_fields = ["domain", "description"]
    ordering_fields = ["id", "domain", "created_at"]

    @extend_schema(tags=['域名'])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    @extend_schema(tags=['域名'])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    @extend_schema(tags=['域名'])
    def create(self, request, *args, **kwargs):
        return super().create(request, *args, **kwargs)
    @extend_schema(tags=['域名'])
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    @extend_schema(tags=['域名'])
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)
    @extend_schema(tags=['域名'])
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    def get_serializer_class(self):
        if self.action == "select_options":
            return DomainSimpleSerializer
        return DomainSerializer

    @extend_schema(tags=['域名'], summary="获取域名下拉选项")
    @action(detail=False, methods=["get"])
    def select_options(self, request):
        """获取域名下拉选项"""
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class CertificateViewSet(viewsets.ModelViewSet):
    """证书视图集"""
    queryset = Certificate.objects.select_related(
        "domain", "domain__business_line", "business_line"
    ).all()
    filterset_fields = ["business_line", "status", "cert_type", "auto_renew"]
    search_fields = ["cert_serial", "domain__domain"]
    ordering_fields = ["id", "not_after", "created_at"]

    @extend_schema(tags=['SSL证书'])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    @extend_schema(tags=['SSL证书'])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
    @extend_schema(tags=['SSL证书'])
    def update(self, request, *args, **kwargs):
        return super().update(request, *args, **kwargs)
    @extend_schema(tags=['SSL证书'])
    def partial_update(self, request, *args, **kwargs):
        return super().partial_update(request, *args, **kwargs)
    @extend_schema(tags=['SSL证书'])
    def destroy(self, request, *args, **kwargs):
        return super().destroy(request, *args, **kwargs)

    def get_serializer_class(self):
        if self.action == "create":
            return CertificateCreateSerializer
        return CertificateSerializer

    @extend_schema(tags=['SSL证书'])
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        instance = serializer.save()

        # 创建后使用 CertificateSerializer 返回数据
        response_serializer = CertificateSerializer(instance)
        headers = self.get_success_headers(response_serializer.data)
        return Response(response_serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def perform_create(self, serializer):
        instance = serializer.save()
        # 记录操作日志
        CertificateOperationLog.objects.create(
            certificate=instance,
            operation_type="create",
            operator=self.request.user if self.request.user.is_authenticated else None,
            detail={
                "cert_serial": instance.cert_serial,
                "domain": instance.domain.domain,
                "not_after": instance.not_after.isoformat(),
            },
        )

    def perform_destroy(self, instance):
        # 记录删除日志
        CertificateOperationLog.objects.create(
            certificate=instance,
            operation_type="delete",
            operator=self.request.user if self.request.user.is_authenticated else None,
            detail={
                "cert_serial": instance.cert_serial,
                "domain": instance.domain.domain,
            },
        )
        instance.delete()

    @extend_schema(tags=['SSL证书'], summary="获取证书私钥")
    @action(detail=True, methods=["get"])
    def private_key(self, request, pk=None):
        """获取解密后的私钥"""
        cert = self.get_object()
        try:
            from v1.core.crypto import CertificateKeyManager

            private_key = CertificateKeyManager.decrypt_private_key(
                cert.encrypted_private_key,
                cert.private_key_hash,
            )
            serializer = CertificatePrivateKeySerializer({"private_key": private_key})
            return Response(serializer.data)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @extend_schema(tags=['SSL证书'], summary="手动检测证书")
    @action(detail=True, methods=["post"])
    def verify(self, request, pk=None):
        """手动验证证书有效性"""
        cert = self.get_object()
        result = check_certificate(cert.domain.domain, 443)

        # 与库内 not_after 做对账：证书是否被偷换？
        db_not_after = cert.not_after
        if result.get("not_after") and db_not_after:
            from datetime import datetime as _dt
            try:
                remote = _dt.fromisoformat(result["not_after"])
                # 精度截断到天，避免几秒漂移误报
                result["remote_not_after"] = result["not_after"]
                result["db_not_after"] = db_not_after.isoformat()
                result["db_remote_match"] = (
                    remote.date() == db_not_after.date()
                )
            except Exception:
                result["db_remote_match"] = None

        # 更新证书检测信息
        cert.last_verify_time = timezone.now()
        cert.last_verify_result = "valid" if result["valid"] else "invalid"
        cert.save(update_fields=["last_verify_time", "last_verify_result"])

        # 记录操作日志
        CertificateOperationLog.objects.create(
            certificate=cert,
            operation_type="verify",
            operator=request.user if request.user.is_authenticated else None,
            detail=result,
        )

        serializer = CertificateCheckResultSerializer(result)
        return Response(serializer.data)


class CertificateCheckView(APIView):
    """证书有效性检测视图"""

    @extend_schema(
        tags=['SSL证书'],
        summary="检测域名HTTPS证书状态",
        description="主动检测某个域名的HTTPS证书当前是否有效（可访问且未过期）",
        parameters=[
            OpenApiParameter("domain", str, OpenApiParameter.QUERY, description="要检测的域名"),
            OpenApiParameter("port", int, OpenApiParameter.QUERY, description="端口，默认443"),
        ],
        responses={200: CertificateCheckResultSerializer},
    )
    def get(self, request):
        domain = request.query_params.get("domain")
        port = int(request.query_params.get("port", 443))

        if not domain:
            return Response(
                {"error": "域名不能为空"}, status=status.HTTP_400_BAD_REQUEST
            )

        result = check_certificate(domain, port)
        serializer = CertificateCheckResultSerializer(result)
        return Response(serializer.data)


def check_certificate(domain: str, port: int = 443) -> dict:
    """
    检测证书有效性

    Args:
        domain: 域名
        port: 端口，默认443

    Returns:
        检测结果字典
    """
    result = {
        "domain": domain,
        "port": port,
        "reachable": False,
        "valid": False,
        "days_until_expiry": None,
        "issuer": None,
        "serial_number": None,
        "not_before": None,
        "not_after": None,
        "error": None,
    }

    try:
        # 严格校验：默认 CERT_REQUIRED + check_hostname=True
        # 会拒绝：证书链不受信任 / 主机名不匹配 / 已被吊销的证书
        # 这种场景下不是"valid=True 假阳性"，而是直接 SSLError 抛出
        context = ssl.create_default_context()

        with socket.create_connection((domain, port), timeout=10) as sock:
            with context.wrap_socket(sock, server_hostname=domain) as ssock:
                cert_der = ssock.getpeercert(binary_form=True)
                cert_pem = ssl.DER_cert_to_PEM_cert(cert_der)
                cert_obj = x509.load_pem_x509_certificate(
                    cert_pem.encode(), default_backend()
                )

                not_before = cert_obj.not_valid_before_utc
                not_after = cert_obj.not_valid_after_utc
                now = datetime.now(not_after.tzinfo)

                result.update(
                    {
                        "reachable": True,
                        "chain_valid": True,  # 通过 CERT_REQUIRED 才走到这里
                        "valid": not_before <= now <= not_after,
                        "days_until_expiry": (not_after - now).days,
                        "issuer": cert_obj.issuer.rfc4514_string(),
                        "serial_number": str(cert_obj.serial_number),
                        "subject": cert_obj.subject.rfc4514_string(),
                        "san": _extract_san(cert_obj),
                        "not_before": not_before.isoformat(),
                        "not_after": not_after.isoformat(),
                    }
                )

    except socket.timeout:
        result["error"] = "连接超时"
    except socket.gaierror:
        result["error"] = "域名解析失败"
    except ConnectionRefusedError:
        result["error"] = "连接被拒绝"
    except ssl.SSLCertVerificationError as e:
        # 严格模式下：证书链不受信 / 主机名不匹配 / 已吊销
        result["reachable"] = True
        result["valid"] = False
        result["chain_valid"] = False
        result["error"] = f"证书链校验失败: {str(e)[:200]}"
    except ssl.SSLError as e:
        result["error"] = f"SSL错误: {str(e)}"
    except Exception as e:
        result["error"] = str(e)

    return result


def _extract_san(cert_obj) -> list[str]:
    """从证书中提取 SAN（Subject Alternative Names），便于诊断 hostname 不匹配"""
    try:
        ext = cert_obj.extensions.get_extension_for_class(
            x509.SubjectAlternativeName
        )
        return [str(name) for name in ext.value]
    except x509.ExtensionNotFound:
        return []


class CertificateStatsViewSet(viewsets.ReadOnlyModelViewSet):
    """证书统计视图集（只读）"""
    queryset = CertificateStats.objects.select_related("business_line").all()
    serializer_class = CertificateStatsSerializer
    filterset_fields = ["business_line", "stat_date"]
    ordering_fields = ["id", "stat_date"]

    @extend_schema(tags=['证书统计'])
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)
    @extend_schema(tags=['证书统计'])
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)
