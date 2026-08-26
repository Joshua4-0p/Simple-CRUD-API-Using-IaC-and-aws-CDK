from aws_cdk import (
    Stack,               # Base class - groups your aws resources together
    RemovalPolicy,       # Controls what happens to resources when you delete the stack
    # Prints useful values (like URLs) after deployment
    CfnOutput,
    Duration,  # lambda timeout,set a timeout for how long the lambda code runs for
    aws_dynamodb as dynamodb,
    aws_lambda as _lambda,
    aws_apigateway as apigw,
)
from constructs import Construct  # The base class for all CDK resources


class CdkTutorialCrudApiStack(Stack):

    def __init__(self, scope: Construct, id: str, **kwargs) -> None:
        # Pass any extra settings (like AWS region) to the parent Stack class
        super().__init__(scope, id, **kwargs)

        # --- DATABASE ---
        # Create a DynamoDB table to store our data
        items_table = dynamodb.Table(  # items_table is a L2 CDk construct that represents a DynamoDB table. L2 CDK because there is Table and TableV2(has enhances feature)
            self,  # means put this construct inside the current stack
            # table_name="cdkDynamodbTable" # this is in the case that you want to give a name to your dynamodb and not allow cloudformation to do so
            "ItemsTable",  # this is the construct ID within the stack, it is not the table name, so each construct has a unique ID within the stack
            partition_key=dynamodb.Attribute(  # configuration settings for the construct table
                name="id",
                type=dynamodb.AttributeType.STRING,
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            # names like billing_mode, partition_key and removal_policy are not just arguments but setting names for dynamodb
            removal_policy=RemovalPolicy.DESTROY,
        )

        api_handler = _lambda.Function(
            self,
            "MyFunction",
            runtime=_lambda.Runtime.PYTHON_3_13,  # python version to use
            # this line specify which file in the lambda folder(lambda) and the function in the file to run(handler)
            handler="index.handler",
            # zips the lambda/ folder and uploads it
            code=_lambda.Code.from_asset("lambda"),
            architecture=_lambda.Architecture.ARM_64,  # Graviton - cheaper and faster
            environment={
                # Pass the table name to the function, this is the env variable, use in the case you have many tables, to specify which table to use.
                "TABLE_NAME": items_table.table_name,
            },
            timeout=Duration.seconds(10),  # Default is 3s, which is too short
            memory_size=128,
        )

        api_endpoints = apigw.LambdaRestApi(
            self,
            "itemsApi",
            handler=api_handler,
            proxy=False,
            rest_api_name="Items Service",
            description="CRUD API for items, built with CDK",

            default_cors_preflight_options=apigw.CorsOptions(
                allow_origins=apigw.Cors.ALL_ORIGINS,
                allow_methods=apigw.Cors.ALL_METHODS,
                allow_headers=apigw.Cors.DEFAULT_HEADERS,
            ),
        )

        # it is something like http://books.com/items
        items = api_endpoints.root.add_resource("items")  # endpints/items/
        items.add_method("GET")  # GET /items
        items.add_method("POST")  # POST /items

        item = items.add_resource("{id}")  # endpoints/items/id/
        item.add_method("GET")  # GET /items/{id}
        item.add_method("PUT")  # PUT /item/{id}, update an item
        item.add_method("DELETE")  # DELETE /item/{id}, delete an item

        # --- PERMISSIONS ---
        # This one line generates the IAM policy that lets lambda read/write Dynamodb
        # Without it, every API call returns AccessDeniedExceptions
        items_table.grant_read_write_data(api_handler)

        # ---OUTPUTS
        # deploy the table name we created to make sure that it exists
        CfnOutput(
            self,
            # this is the construct ID within the stack.
            "TableName",
            # table_name is a built-in property provided by the CDK dynamodb table construct
            value=items_table.table_name,
            description="DynamoDB table name",
        )
        # Deploy the Api gateway and see if it really exists
        CfnOutput(
            self,
            "ApiUrl",
            value=api_endpoints.url,
            description="API Gateway endpoint URL",
        )
