import boto3

from config import (
    AWS_SQS_REGION,
    AWS_SQS_ENDPOINT,
    AWS_SQS_ACCESS_KEY,
    AWS_SQS_SECRET_ACCESS_KEY,

    QUEUE_URL,
)

sqs = boto3.client(
    "sqs",
    region_name=AWS_SQS_REGION,
    endpoint_url=AWS_SQS_ENDPOINT,
    aws_access_key_id=AWS_SQS_ACCESS_KEY,
    aws_secret_access_key=AWS_SQS_SECRET_ACCESS_KEY,
)

def receive_message():
    response = sqs.receive_message(
        QueueUrl=QUEUE_URL,
        MaxNumberOfMessages=1,
        WaitTimeSeconds=10,
    )

    messages = response.get("Messages", [])
    return messages[0] if messages else None


def delete_message(receipt_handle):
    sqs.delete_message(
        QueueUrl=QUEUE_URL,
        ReceiptHandle=receipt_handle,
    )
