import os, json, uuid, logging, datetime
import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

TABLE = os.environ.get("TABLE_NAME", "contacts")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE)

def _resp(status, body):
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type,x-api-key",
            "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
        },
        "body": json.dumps(body, ensure_ascii=False),
    }

def _now():
    return datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"

def handler(event, context):
    try:
        data = json.loads(event.get("body") or "{}")
    except Exception:
        return _resp(400, {"message": "invalid json"})

    name = data.get("name")
    email = data.get("email")
    phone = data.get("phone", "")
    tag = data.get("tag", "other")

    if not isinstance(name, str) or not name.strip() or not isinstance(email, str) or not email.strip():
        return _resp(400, {"message": "name and email are required"})

    item = {
        "id": str(uuid.uuid4()),
        "name": name.strip(),
        "email": email.strip(),
        "phone": phone.strip() if isinstance(phone, str) else "",
        "tag": tag.strip() if isinstance(tag, str) else "other",
        "created_at": _now(),
        "updated_at": _now(),
    }
    try:
        table.put_item(Item=item)
        return _resp(201, item)
    except Exception as e:
        logger.exception("put failed: %s", e)
        return _resp(500, {"message": "internal error"})
