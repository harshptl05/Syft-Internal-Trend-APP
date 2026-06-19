from google.cloud import firestore
from typing import Dict, Tuple
import os
import bcrypt


dirname = os.path.dirname(os.path.abspath(__file__))
db = firestore.Client.from_service_account_json(dirname + "/SECRET/syft-mvp-1-firebase-adminsdk-87jfa-116f6d0e5a.json")
with open(dirname + '/SECRET/admin_access_codes.txt', 'r') as aac_fp:
    admin_access_codes = aac_fp.readlines()
with open(dirname + '/SECRET/labeler_access_codes.txt', 'r') as lac_fp:
    labeler_access_codes = lac_fp.readlines()


def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed_password.decode('utf-8')

def check_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def authorize_admin(email: str, password: str) -> Tuple[int, str, Dict]:
    try:
        query = list(db.collection('SITA-admins').where('email', '==', email).stream())
        if len(query) == 0:
            return 404, 'User not found', {}
        else:
            user_dict = query[0].to_dict()
            if check_password(password, user_dict['password']):
                return 200, 'User authorized', {
                    'name': user_dict['name']
                }
            else:
                return 401, 'Unauthorized', {}
    except Exception as e:
        return 500, 'Internal Server Error', {}
        
def authorize_labeler(email: str, password: str) -> Tuple[int, str, Dict]:
    try:
        query = list(db.collection('SITA-labelers').where('email', '==', email).stream())
        if len(query) == 0:
            return 404, 'User not found', {}
        else:
            user_dict = query[0].to_dict()
            if check_password(password, user_dict['password']):
                return 200, 'User authorized', {
                    'name': user_dict['name'],
                    'votes': user_dict.get('votes', 0)
                }
            else:
                return 401, 'Unauthorized', {}
    except:
        return 500, 'Internal Server Error', {}
        
def signup_admin(name: str, email: str, password: str, access_code: str) -> Tuple[int, str]:
    try:
        if access_code not in admin_access_codes:
            return 401, 'Unauthorized'
        else:
            query = list(db.collection('SITA-admins').where('email', '==', email).stream())
            if len(query) > 0:
                return 410, 'User already exists'

            doc_ref = db.collection('SITA-admins').document(email)
            doc_ref.set({
                'email': email,
                'name': name,
                'password': hash_password(password)
            })
            return 200, 'User successfully created'
    except:
        return 500, 'Internal server error'
    
def signup_labeler(name: str, email: str, password: str, access_code: str) -> Tuple[int, str]:
    try:
        if access_code not in labeler_access_codes:
            return 401, 'Unauthorized'
        else:
            query = list(db.collection('SITA-labelers').where('email', '==', email).stream())
            if len(query) > 0:
                return 410, 'User already exists'

            doc_ref = db.collection('SITA-labelers').document(email)
            doc_ref.set({
                'email': email,
                'name': name,
                'password': hash_password(password)
            })
            return 200, 'User successfully created'
    except:
        return 500, 'Internal Server Error'
    