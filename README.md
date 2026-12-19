# Serverless CRUD API with AWS CDK (Python)

API Gateway → Lambda (Python 3.13, ARM64) → DynamoDB, all defined in
[cdk_tutorial_crud_api_stack.py](cdk_tutorial_crud_api/cdk_tutorial_crud_api_stack.py).

## Setup

```bash
python -m venv .venv
source .venv/Scripts/activate        # Git Bash on Windows (macOS/Linux: .venv/bin/activate)
pip install -r requirements.txt -r requirements-dev.txt
```

## CDK workflow

```bash
pytest                 # unit test: asserts the synthesized template
cdk ls                 # list stacks in the app
cdk synth              # generate the CloudFormation template (cdk.out/)
cdk bootstrap          # one-time per account/region: assets bucket + deploy roles
cdk diff               # what will change in AWS
cdk deploy             # create/update the stack, prints ApiUrl
cdk destroy            # delete everything (table is RemovalPolicy.DESTROY)
```

## Endpoints

| Method | Path          | Action        |
|--------|---------------|---------------|
| GET    | /items        | list items    |
| POST   | /items        | create item   |
| GET    | /items/{id}   | get one item  |
| PUT    | /items/{id}   | update item   |
| DELETE | /items/{id}   | delete item   |

## Try it (Git Bash)

```bash
API=$(aws cloudformation describe-stacks --stack-name CdkTutorialCrudApiStack \
  --query "Stacks[0].Outputs[?OutputKey=='ApiUrl'].OutputValue" --output text)

# Create
curl -s -X POST "${API}items" -H "Content-Type: application/json" \
  -d '{"name":"Laptop","description":"MacBook Pro"}'

# Copy the "id" from the response
ID=<paste-id-here>

curl -s "${API}items"                       # list
curl -s "${API}items/$ID"                   # get one
curl -s -X PUT "${API}items/$ID" -H "Content-Type: application/json" \
  -d '{"name":"Laptop","description":"MacBook Air"}'   # update
curl -s -X DELETE "${API}items/$ID"         # delete
curl -s -i "${API}items/$ID"                # now 404

# See the data straight in DynamoDB
aws dynamodb scan --table-name $(aws cloudformation describe-stacks \
  --stack-name CdkTutorialCrudApiStack \
  --query "Stacks[0].Outputs[?OutputKey=='TableName'].OutputValue" --output text)
```
