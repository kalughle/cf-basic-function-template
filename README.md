# CF Basic Function Template

A CloudFormation template (`cf-basic-function-template.yaml`, v1.0.0) that deploys a basic Python Lambda function with its IAM role and log group, plus optional SNS notifications, error alerting, and EventBridge scheduling. Use it as a starting point for your own functions.

The included sample code looks up the AWS account ID and publishes it to an SNS topic.

## What gets created

| Resource | When |
|---|---|
| Lambda function, IAM role, log policy, CloudWatch log group | Always |
| SNS publish policy for messages | A message topic ARN or message email is provided |
| SNS message topic | A message email is provided without a topic ARN |
| SNS message email subscription | A message email is provided |
| SNS publish policy for errors, CloudWatch error alarm | An error topic ARN or error email is provided |
| SNS error topic | An error email is provided without a topic ARN |
| SNS error email subscription | An error email is provided |
| EventBridge schedule, IAM role, and policy | A cron schedule is provided |

## Resource type reference

- [`AWS::Lambda::Function`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-lambda-function.html)
- [`AWS::IAM::Role`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-role.html)
- [`AWS::IAM::Policy`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-iam-policy.html)
- [`AWS::Logs::LogGroup`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-logs-loggroup.html)
- [`AWS::CloudWatch::Alarm`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-cloudwatch-alarm.html)
- [`AWS::SNS::Topic`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sns-topic.html)
- [`AWS::SNS::Subscription`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-sns-subscription.html)
- [`AWS::Scheduler::Schedule`](https://docs.aws.amazon.com/AWSCloudFormation/latest/TemplateReference/aws-resource-scheduler-schedule.html)

## Prerequisites

- An AWS account with permission to manage CloudFormation, Lambda, IAM, CloudWatch, SNS, and EventBridge Scheduler
- [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html), if deploying from the command line
- No existing log group named `/aws/lambda/<function name>`

## Deployment

### AWS CLI

Parameters without a default must be supplied, even if empty.

```bash
aws cloudformation deploy \
  --template-file cf-basic-function-template.yaml \
  --stack-name CF-Basic-Function-Template \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides \
    pTemplateVersion=v1.0.0 \
    pFunctionMessageTopicArn="" \
    pFunctionMessageEmail="you@example.com" \
    pFunctionErrorTopicArn="" \
    pFunctionErrorEmail="you@example.com" \
    pEventbridgeCronSchedule=""
```

### AWS Console

1. Open **CloudFormation** and choose **Create stack** with new resources.
2. Upload `cf-basic-function-template.yaml`.
3. Enter a stack name and parameters.
4. Acknowledge that the stack creates named IAM resources, then submit.

**Confirm your email subscriptions.** AWS sends a confirmation link to each address you provide. No notifications arrive until you accept.

## Parameters

### Function

| Name | Parameter | Default | Description |
|---|---|---|---|
| Function Name | `pFunctionName` | `cf-basic-function-template` | 5–30 characters: lowercase letters, numbers, hyphens |
| Function Runtime | `pFunctionRuntime` | `python3.14` | Lambda runtime. The sample code is Python |
| Function Memory | `pFunctionMemory` | `128` | Memory in MB. The template accepts 128–32768, but standard Lambda functions are limited to 10240 |
| Function Timeout | `pFunctionTimeout` | `10` | Timeout in seconds (1–1800) |
| Function LogGroup Retention | `pFunctionLogGroupRetention` | `30` | Days to keep logs. `0` keeps them indefinitely. Other values must be ones CloudWatch Logs allows |

### Notifications (optional)

| Name | Parameter | Description |
|---|---|---|
| Function Message Topic ARN | `pFunctionMessageTopicArn` | Existing SNS topic for function messages |
| Function Message Email | `pFunctionMessageEmail` | Email address to subscribe to function messages |
| Function Error Topic ARN | `pFunctionErrorTopicArn` | Existing SNS topic for error alarms |
| Function Error Email | `pFunctionErrorEmail` | Email address to subscribe to error alarms |

> **Note:** The sample code needs a message topic. Provide `pFunctionMessageTopicArn` or `pFunctionMessageEmail`, or every invocation will fail.

The error alarm triggers on one or more function errors within a 60-second period.

### Scheduling (optional)

| Name | Parameter | Default | Description |
|---|---|---|---|
| Eventbridge Cron Schedule | `pEventbridgeCronSchedule` | none | For example, `cron(0 2 * * ? *)`. Leave empty for no schedule. See [schedule types](https://docs.aws.amazon.com/scheduler/latest/UserGuide/schedule-types.html#cron-based) |
| Eventbridge Cron Schedule Status | `pEventbridgeCronScheduleStatus` | `Enabled` | `Enabled` or `Disabled` |

The schedule's time zone is chosen from the deployment Region (for example, `us-west-2` uses `America/Los_Angeles`). Unmapped Regions use UTC.

### Template information

| Name | Parameter | Default | Description |
|---|---|---|---|
| Suggested Stack Name | `pSuggestedStackName` | `CF-Basic-Function-Template` | Suggested stack name, for reference only |
| Template Filename | `pTemplateFileName` | `cf-basic-function-template.yaml` | Template file name |
| Template Version | `pTemplateVersion` | none | Must be `v1.0.0` |

## Outputs

The stack outputs include `TemplateFilename`, `TemplateVersion`, and `LambdaFunctionName`.

## Testing

```bash
aws lambda invoke --function-name cf-basic-function-template response.json
```

With a confirmed message subscription, you will receive an email titled `[TEST] Lambda Test`. Logs are in `/aws/lambda/<function name>`.

## Customizing

Replace the inline code under `Code.ZipFile` with your own, and add any IAM permissions it needs to the Lambda role.

## Cleanup

```bash
aws cloudformation delete-stack --stack-name CF-Basic-Function-Template
```

This also deletes the log group and its logs. Existing SNS topics that you supplied are not deleted.

## Author

Developed by **Joseph Waddington**.

## License

This project is licensed under the [MIT License](LICENSE).