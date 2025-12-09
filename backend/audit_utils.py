from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime, timezone
import uuid
import json

async def create_audit_log(
    db: AsyncIOMotorDatabase,
    user_id: str,
    action: str,
    entity: str,
    entity_id: str,
    old_value: any = None,
    new_value: any = None
):
    """Create an audit log entry"""
    log_entry = {
        "log_id": str(uuid.uuid4()),
        "user_id": user_id,
        "action": action,
        "entity": entity,
        "entity_id": entity_id,
        "old_value": json.dumps(old_value) if old_value else None,
        "new_value": json.dumps(new_value) if new_value else None,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    
    await db.audit_logs.insert_one(log_entry)
