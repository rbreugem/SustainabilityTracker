import boto3
import botocore
import os

BUCKET = os.environ.get('MINIO_BUCKET', 'st-dev')
ENDPOINT = os.environ.get('MINIO_ENDPOINT', 'http://localhost:9000')
USER = os.environ.get('MINIO_ROOT_USER', 'stminio')
PASS = os.environ.get('MINIO_ROOT_PASSWORD', 'stminio123')

def main():
    config = botocore.client.Config(signature_version='s3v4')
    s3 = boto3.client('s3', endpoint_url=ENDPOINT, aws_access_key_id=USER, aws_secret_access_key=PASS, config=config)
    try:
        s3.create_bucket(Bucket=BUCKET)
        print(f'Bucket created or already existed: {BUCKET}')
        resp = s3.list_buckets()
        print('Buckets:')
        for b in resp.get('Buckets', []):
            print(' -', b['Name'])
    except Exception as e:
        print('Error creating bucket:', e)

if __name__ == '__main__':
    main()
