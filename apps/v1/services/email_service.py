# -*- coding: utf-8 -*-
"""
邮件服务模块（通用）
"""
from django.core.mail import EmailMessage
from django.conf import settings


def test_email_connection():
    """测试邮件连接"""
    try:
        email = EmailMessage(
            subject='AsiacomOps 邮件测试',
            body='这是一封测试邮件，用于验证邮件配置是否正确。',
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=['blly1904@163.com'],
        )
        email.send(fail_silently=False)
        return True, "邮件发送成功"
    except Exception as e:
        return False, f"邮件发送失败: {str(e)}"
