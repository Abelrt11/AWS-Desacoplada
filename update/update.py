import os, json, logging, datetime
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

UPDATABLE = ("name", "email", "phone", "tag")

def handler(event, context):
    path = (event or {}).get("pathParameters") or {}
    _id = path.get("id")
    if not _id:
        return _resp(400, {"message": "id required"})

    try:
        data = json.loads(event.get("body") or "{}")
    except Exception:
        return _resp(400, {"message": "invalid json"})

    expr, names, vals = [], {}, {}
    for k in UPDATABLE:
        if k in data and isinstance(data[k], str):
            names[f"#{k}"] = k
            vals[f":{k}"] = data[k].strip()
            expr.append(f"#{k} = :{k}")

    if not expr:
        return _resp(400, {"message": "no fields to update"})

    names["#updated_at"] = "updated_at"
    vals[":updated_at"] = _now()
    expr.append("#updated_at = :updated_at")

    try:
        r = table.update_item(
            Key={"id": _id},
            UpdateExpression="SET " + ", ".join(expr),
            ExpressionAttributeNames=names,
            ExpressionAttributeValues=vals,
            ReturnValues="ALL_NEW",
        )
        attrs = r.get("Attributes")
        if not attrs:
            return _resp(404, {"message": "not found"})
        return _resp(200, attrs)
    except Exception as e:
        logger.exception("update failed: %s", e)
        return _resp(500, {"message": "internal error"})
