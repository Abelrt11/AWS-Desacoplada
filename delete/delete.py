import os, json, logging
import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

TABLE = os.environ.get("TABLE_NAME", "contacts")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(TABLE)

def handler(event, context):
    path = (event or {}).get("pathParameters") or {}
    _id = path.get("id")
    if not _id:
        return {
            "statusCode": 400,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "Content-Type,x-api-key",
                "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
            },
            "body": json.dumps({"message": "id required"}),
        }

    try:
        table.delete_item(Key={"id": _id})
        return {
            "statusCode": 204,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "Content-Type,x-api-key",
                "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
            },
            "body": "",
        }
    except Exception as e:
        logger.exception("delete failed: %s", e)
        return {
            "statusCode": 500,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "Content-Type,x-api-key",
                "Access-Control-Allow-Methods": "GET,POST,PUT,DELETE,OPTIONS",
            },
            "body": json.dumps({"message": "internal error"}),
        }
