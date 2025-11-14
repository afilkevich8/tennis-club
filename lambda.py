import boto3
import logging
import json

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.WARNING)

# Initialize AWS SES client
ses = boto3.client("ses", region_name="eu-north-1")

SENDER = "afilkevich8@gmail.com"
SUBJECT = "Lambda Notification"


def lambda_handler(event, context):
    logger.warning('lambda start')

    # Extract body from event (SQS message, etc.)
    body_str = event['Records'][0]['body']
    logger.warning('received:' + str(body_str))
    body = json.loads(body_str)

    RECIPIENT = body['email']
    print(RECIPIENT)

    # Send email using SES
    try:
        response = ses.send_email(
            Source=SENDER,
            Destination={"ToAddresses": [RECIPIENT]},
            Message={
                "Subject": {"Data": SUBJECT},
                "Body": {
                    "Text": {"Data": f"Welcome to our club  {body['firstname']} {body['lastname']}"}
                }
            }
        )
        logger.warning("Email sent successfully: " + str(response))
    except Exception as e:
        logger.error("Error sending email: " + str(e))

    return {"status": "done"}