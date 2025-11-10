import os, json, logging
from decimal import Decimal
import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

TABLE = os.environ.get("TABLE_NAME", "contacts")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE)

def _to_python(v):
    if isinstance(v, Decimal):
        return int(v) if v % 1 == 0 else float(v)
    if isinstance(v, list):
        return [_to_python(x) for x in v]
    if isinstance(v, dict):
        return {k: _to_python(x) for k, x in v.items()}
    return v

def _resp(status, body):
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type,x-api-key",
            "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
        },
        "body": json.dumps(_to_python(body), ensure_ascii=False),
    }

def handler(event, context):
    path = (event or {}).get("pathParameters") or {}
    _id = path.get("id")
    if not _id:
        return _resp(400, {"message": "id required"})
    try:
        r = table.get_item(Key={"id": _id})
        item = r.get("Item")
        if not item:
            return _resp(404, {"message": "not found"})
        return _resp(200, item)
    except Exception as e:
        logger.exception("get failed: %s", e)
        return _resp(500, {"message": "internal error"})
