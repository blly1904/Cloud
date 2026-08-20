"""
证书私钥加密管理工具
"""
import base64
import hashlib
from typing import Tuple, Optional

from cryptography.fernet import Fernet
from django.conf import settings


class FernetEncryptor:
    """通用 Fernet 加密工具类"""

    _instance: Optional[Fernet] = None

    @classmethod
    def get_fernet(cls) -> Fernet:
        """获取 Fernet 实例（单例）"""
        if cls._instance is None:
            key = getattr(settings, "FERNET_ENCRYPTION_KEY", None)
            if not key:
                raise ValueError("FERNET_ENCRYPTION_KEY not configured")
            fernet_key = base64.urlsafe_b64encode(hashlib.sha256(key.encode()).digest())
            cls._instance = Fernet(fernet_key)
        return cls._instance

    @classmethod
    def encrypt(cls, plain_text: str) -> str:
        """加密字符串"""
        fernet = cls.get_fernet()
        return fernet.encrypt(plain_text.encode()).decode()

    @classmethod
    def decrypt(cls, encrypted_text: str) -> str:
        """解密字符串"""
        fernet = cls.get_fernet()
        return fernet.decrypt(encrypted_text.encode()).decode()


class CertificateKeyManager:
    """证书私钥加密管理"""

    @staticmethod
    def get_encryption_key() -> bytes:
        """从设置获取加密密钥"""
        key = getattr(settings, "CERT_PRIVATE_KEY_ENCRYPTION_KEY", None)
        if not key:
            raise ValueError("CERT_PRIVATE_KEY_ENCRYPTION_KEY not configured")
        return base64.urlsafe_b64encode(hashlib.sha256(key.encode()).digest())

    @classmethod
    def encrypt_private_key(cls, private_key: str) -> Tuple[str, str]:
        """
        加密私钥

        Args:
            private_key: 原始私钥内容

        Returns:
            (加密内容, 哈希值)
        """
        key = cls.get_encryption_key()
        fernet = Fernet(key)
        encrypted = fernet.encrypt(private_key.encode())
        key_hash = hashlib.sha256(private_key.encode()).hexdigest()
        return encrypted.decode(), key_hash

    @classmethod
    def decrypt_private_key(cls, encrypted_key: str, key_hash: str) -> str:
        """
        解密私钥

        Args:
            encrypted_key: 加密后的私钥
            key_hash: 私钥哈希（用于校验）

        Returns:
            解密后的私钥内容
        """
        key = cls.get_encryption_key()
        fernet = Fernet(key)
        decrypted = fernet.decrypt(encrypted_key.encode())

        if hashlib.sha256(decrypted).hexdigest() != key_hash:
            raise ValueError("Private key hash mismatch")

        return decrypted.decode()
