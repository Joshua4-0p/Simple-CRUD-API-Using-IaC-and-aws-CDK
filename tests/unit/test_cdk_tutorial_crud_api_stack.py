import aws_cdk as core
import aws_cdk.assertions as assertions

from cdk_tutorial_crud_api.cdk_tutorial_crud_api_stack import CdkTutorialCrudApiStack


def test_crud_api_resources_created():
    app = core.App()
    stack = CdkTutorialCrudApiStack(app, "cdk-tutorial-crud-api")
    template = assertions.Template.from_stack(stack)

    # DynamoDB table keyed on "id", on-demand billing
    template.has_resource_properties("AWS::DynamoDB::Table", {
        "KeySchema": [{"AttributeName": "id", "KeyType": "HASH"}],
        "BillingMode": "PAY_PER_REQUEST",
    })

    # Lambda gets the table name through an environment variable
    template.has_resource_properties("AWS::Lambda::Function", {
        "Handler": "index.handler",
        "Runtime": "python3.13",
        "Environment": {"Variables": {"TABLE_NAME": assertions.Match.any_value()}},
    })

    # 5 CRUD methods + 3 CORS OPTIONS methods (/, /items, /items/{id})
    template.resource_count_is("AWS::ApiGateway::Method", 8)
