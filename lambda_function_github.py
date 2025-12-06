import json
import requests
import resend
import boto3  # AWS SDK for Python
from botocore.exceptions import ClientError

# --- AWS Secrets Manager Setup ---
# Initialize the Secrets Manager client
secrets_client = boto3.client('secretsmanager')
# IMPORTANT: This name MUST match the name you gave your secret in AWS Secrets Manager
SECRET_NAME = "lego_reporter/credentials" 

def get_secret():
    """Fetches secrets from AWS Secrets Manager."""
    try:
        get_secret_value_response = secrets_client.get_secret_value(SecretId=SECRET_NAME)
        # Secrets Manager can store a string or binary. We'll assume JSON string.
        secrets = json.loads(get_secret_value_response['SecretString'])
        return secrets
    except ClientError as e:
        # For a list of exceptions thrown, see
        # https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html
        raise e

# --- Main Lambda Handler ---
def lambda_handler(event, context):
    """The main function that AWS Lambda will call."""
    print("Starting LEGO collection report...")

    # 1. Fetch credentials from Secrets Manager
    try:
        secrets = get_secret()
        resend.api_key = secrets['RESEND_API_KEY']
        api_key = secrets['BRICKECONOMY_API_KEY']
    except Exception as e:
        print(f"Error: Could not retrieve secrets from Secrets Manager. {e}")
        return {'statusCode': 500, 'body': 'Failed to retrieve credentials.'}

    # 2. Fetch data from BrickEconomy API
    url = "https://www.brickeconomy.com/api/v1/collection/sets"
    headers = {
        "accept": "application/json",
        "x-apikey": api_key,
        "User-Agent": "AWS-Lambda-LEGO-Reporter/1.0"
    }
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        collection_data = response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from BrickEconomy API: {e}")
        return {'statusCode': 500, 'body': 'Failed to fetch data from BrickEconomy.'}

    # 3. Send Email
    if collection_data and "data" in collection_data:
        sets_count = collection_data["data"]["sets_count"]
        current_value = collection_data["data"]["current_value"]
        currency = collection_data["data"]["currency"]

        email_subject = "Your LEGO Collection Value Update"
        email_body = f"""
        Hello,

        Here is your latest LEGO collection summary from BrickEconomy:

        - Total Sets: {sets_count}
        - Current Value: {currency} {current_value:,.2f}

        Best regards,
        Your AWS Lambda Script
        """
        
        # IMPORTANT: CHANGE THESE to your actual email addresses
        sender_email = "sender@example.com" 
        recipient_email = "recipient@example.com"       

        try:
            params = {
                "from": sender_email,
                "to": [recipient_email],
                "subject": email_subject,
                "html": f"<pre>{email_body}</pre>"
            }
            r = resend.Emails.send(params)
            print(f"Email sent successfully! Resend ID: {r['id']}")
            return {'statusCode': 200, 'body': 'Report sent successfully.'}
        except Exception as e:
            print(f"Failed to send email: {e}")
            return {'statusCode': 500, 'body': 'Failed to send email.'}
    else:
        print("Could not retrieve collection data from API.")
        return {'statusCode': 404, 'body': 'No data found in API response.'}
