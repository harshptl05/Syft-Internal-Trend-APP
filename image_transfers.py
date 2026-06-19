import json
import os
import boto3
import zipfile
import tempfile
from google.cloud import firestore
from typing import List, Dict


dirname = os.path.dirname(os.path.abspath(__file__))
db = firestore.Client.from_service_account_json(dirname + "/static/SECRET/syft-mvp-1-firebase-adminsdk-87jfa-116f6d0e5a.json")
s3_client = boto3.client('s3')
S3_BUCKET_NAME = 'syft-trend-trainer-app-images'
S3_FOLDER_PATH = 'prod/images/'

def upload_images_to_s3(zip_file):
    with tempfile.TemporaryDirectory() as temp_dir:
        zip_path = os.path.join(temp_dir, 'uploaded.zip')
        zip_file.save(zip_path)

        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)

        uploaded_files = []
        for root, _, files in os.walk(temp_dir):
            for file in files:
                if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):  # Ensure it's an image
                    file_path = os.path.join(root, file)
                    s3_key = f"{S3_FOLDER_PATH}{file}"  # Define S3 path
                    s3_client.upload_file(file_path, S3_BUCKET_NAME, s3_key)
                    uploaded_files.append(s3_key)

    return uploaded_files

def add_image_into_db(img_key, img_url):
    doc_ref = db.collection("SITA-image-urls").document(img_key)
    doc_ref.set({"image_url": img_url})

def add_image_urls_to_firestore(images: Dict):
    try:
        image_urls = []
        for img_key in images:
            add_image_into_db(img_key, images[img_key])
            image_urls.append(images[img_key])
        
        return image_urls
    except Exception as e:
        return []
    
def upload_images_and_sync_db(zip_file):
    uploaded_files = upload_images_to_s3(zip_file=zip_file)
    status = add_image_urls_to_firestore(new_image_paths=uploaded_files)
    return status