import json

import boto3
from django.conf import settings
from django.core.serializers.json import DjangoJSONEncoder
from django.forms.models import model_to_dict


def send_message_to_queue(message_body):
    print('send meesage' + settings.QUEUE_URL)
    sqs = boto3.client('sqs',
                       region_name=settings.AWS_REGION,
                       aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
                       aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY
                       )

    response = sqs.send_message(
        QueueUrl=settings.QUEUE_URL,
        MessageBody=json.dumps(model_to_dict(message_body), cls=DjangoJSONEncoder),
        MessageGroupId='1'
    )
    return response
