from google.cloud import firestore
import os
from typing import List, Union, Dict
import random
import requests
import json


dirname = os.path.dirname(os.path.abspath(__file__))
db = firestore.Client.from_service_account_json(dirname + "/static/SECRET/syft-mvp-1-firebase-adminsdk-87jfa-116f6d0e5a.json")

def add_trend_helper(trends: Dict[str, str]):
    try:
        for trend_name in trends:
            doc_ref = db.collection('SITA-labeled-trends').document(trend_name)
            if doc_ref.get().exists:
                continue
            else:
                doc_ref.set({
                    'iamges': [],
                    'reference_url': trends[trend_name]
                })
        return 200, 'Trends successfully created'
    except:
        return 500, 'Internal Server error'
    
def remove_trend(trend: str):
    try:
        doc_ref = db.collection('SITA-labeled-trends').document(trend)
        if not doc_ref.get().exists:
            return 404, 'Trend not found'
        else:
            doc_ref.delete()
            return 200, 'Trend deleted successfully'
    except:
        return 500, 'Internal server error'
    
def get_trends() -> Dict[str, Dict]:
    try:
        doc_refs = db.collection('SITA-labeled-trends').stream()

        trend_dict = {
            doc.id: doc.to_dict() for doc in doc_refs
        }

        return trend_dict
    except:
        return 500, 'Internal server error'
    
def add_labeler_count(labeler_email: str):
    try:
        doc_ref = db.collection('SITA-labelers').document(labeler_email)
        if not doc_ref.get().exists:
            return 400, 'User not found'
        
        current_label_votes = doc_ref.get().to_dict().get('votes', 0) + 1
         
        doc_ref.update({
            'votes': current_label_votes
        })
        return 200, 'User updated successfully'
    except:
        return 500, 'Internal server error'
    
def get_user_votes(labeler_email: str):
    try:
        doc_ref = db.collection('SITA-labelers').document(labeler_email)
        if not doc_ref.get().exists:
            return 400, 'User not found'
        
        return doc_ref.get().to_dict().get('votes', 0)
    except:
        return 500, 'Internal server error'

def add_image_vote(image_key: Union[str, List[str]], trend: str):
    try:
        doc_ref = db.collection('SITA-labeled-trends').document(trend)
        if not doc_ref.get().exists:
            return 404, 'Trend not found'
        
        current_images = doc_ref.get().to_dict().get('images', {})

        if type(image_key) == str:
            image_key = [image_key]

        for im_key in image_key:
            current_images[im_key] = current_images.get(im_key, 0) + 1

        doc_ref.update({'images': current_images})
        return 200, 'Voted added for trend succesfully'
    except Exception as e:
        print(e)
        return 500, 'Internal Server error'

def get_random_trend():
    try:
        doc_refs = db.collection('SITA-labeled-trends').list_documents()
        doc_ids = [doc.id for doc in doc_refs]

        if not doc_ids:
            return 404, 'Documents not found'
        
        random_doc_id = random.choice(doc_ids)
        random_doc = db.collection('SITA-labeled-trends').document(random_doc_id).get()
        return random_doc_id, random_doc.to_dict()['reference_url']
    except Exception as e:
        return 500, 'Internal Server error: ' + str(e)

def fetch_images():
    try:
        doc_refs = db.collection('SITA-image-urls').list_documents()
        doc_ids = [doc.id for doc in doc_refs]

        random_doc_ids = random.sample(doc_ids, 8)
        image_urls = []
        for doc_id in random_doc_ids:
            doc = db.collection('SITA-image-urls').document(doc_id).get()
            if doc.exists and "image_url" in doc.to_dict():
                image_urls.append((doc_id, doc.to_dict()["image_url"]))
        return image_urls
    except:
        return 500, 'Internal Server error'
    
# def upload_images(zip_file):