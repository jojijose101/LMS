from .models import AuditLog


def create_audit_log(user, action, target_model=None, target_id=None, metadata=None):
    AuditLog.objects.create(
        user=user,
        action=action,
        target_model=target_model,
        target_id=str(target_id) if target_id else None,
        metadata=metadata or {}
    )