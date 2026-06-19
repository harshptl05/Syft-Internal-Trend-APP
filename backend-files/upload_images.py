import json
import boto3
import random
import os
from google.cloud import firestore
import tqdm


s3_client = boto3.client('s3')
dirname = os.path.dirname(os.path.abspath(__file__))
db = firestore.Client.from_service_account_json(dirname + "/../static/SECRET/syft-mvp-1-firebase-adminsdk-87jfa-116f6d0e5a.json")
BUCKET_NAME = 'syft-trend-trainer-app-images'
FOLDER_PATH = 'prod/images/'

def add_image(img_key, img_url):
    doc_ref = db.collection('SITA-image-urls').document(img_key)
    doc_ref.set({
        'image_url': img_url
    })

def add_image_urls_to_firestore():
    try:
        s3_objects = s3_client.list_objects_v2(Bucket=BUCKET_NAME, Prefix=FOLDER_PATH)
        obj_keys = [obj['Key'] for obj in s3_objects.get('Contents', []) if obj['Key'] != FOLDER_PATH]

        if len(obj_keys) == 0:
            return {
                'statusCode': 500,
                'body': 'Not enough images in s3 to perform pull'
            }

        images = []
        for img_path in tqdm.tqdm(obj_keys):
            # img_url = s3_client.generate_presigned_url('get_object', Params={'Bucket': BUCKET_NAME, 'Key': img_path}, ExpiresIn=604800)
            img_url = f'https://{BUCKET_NAME}.s3.amazonaws.com/{img_path}'
            img_key = img_path.replace(FOLDER_PATH, '')
            add_image(img_key, img_url)

        return {
            'statusCode': 200,
            'body': json.dumps({
                'images': images
            })
        }
    except Exception as e:
        return {
            'statusCode': 500,
            'body': str(e)
        }
    
add_image_urls_to_firestore()