
# AWS LEGO Value Reporter

A serverless Python script that runs on AWS Lambda. It fetches a LEGO collection's current value from the BrickEconomy API and sends a weekly email report using the Resend API.

## Features

- Runs automatically every week using Amazon EventBridge.
- Fetches data securely from the BrickEconomy API.
- Sends a formatted HTML email via Resend.
- Credentials are stored securely in AWS Secrets Manager, not in the code.

## AWS Architecture

This project uses:
- **AWS Lambda:** To run the Python code.
- **Amazon EventBridge:** To schedule the function to run weekly.
- **AWS Secrets Manager:** To securely store API keys.
- **Amazon CloudWatch:** For logging.

## Setup Instructions

1. **Create AWS Resources:**
   - Create an IAM user with `Lambda`, `SecretsManager`, and `EventBridge` permissions.
   - In AWS Secrets Manager, create a new secret named `lego_reporter/credentials` with two key/value pairs:
     - `RESEND_API_KEY`: Your Resend API key.
     - `BRICKECONOMY_API_KEY`: Your BrickEconomy API key.

2. **Deploy the Function:**
   - Install dependencies: `pip install -r requirements.txt -t ./package`
   - Copy `lambda_function.py` into the `package` directory.
   - Zip the contents of the `package` directory.
   - Create a new Lambda function in AWS and upload the zip file.
   - Add the `SecretsManagerReadWrite` policy to the function's execution role.
   - Create an EventBridge schedule trigger to run the function weekly.

3. **Configure the Script:**
   - Edit the `sender_email` and `recipient_email` variables in `lambda_function.py`.

## Requirements

- `requests`
- `resend`
- `boto3` (included in AWS Lambda)