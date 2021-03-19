import json, boto3, logging
import cfnresponse
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    logger.info("event: {}".format(event))
    try:
        bucket = event["ResourceProperties"]["BucketName"]
        logger.info("bucket: {}, event['RequestType']: {}".format(bucket,event["RequestType"]))

        # Only trigger on a Delete event
        if event["RequestType"] == "Delete":
            s3client = boto3.client("s3")

            ### ===== COLLECTION SECTION =====
            # Set starter lists and variables
            workingList = []
            isTruncated = True
            lastKeyMarker = ""
            lastVersionIdMarker = "null"

            # Only 1000 objects can be returned by "list_object_versions" at a time. So we have to loop through 1000 at a time to get a full list. We
            # use "IsTruncated" to understand if there are more files after this request, and if so we pass the "NextKeyMarker" and 
            # "NextVersionIdMarker" to the proceeding API call until we see "IsTruncated" is False. Then we pull BOTH "Versions" and "DeleteMarkers" 
            # to assure we get everything
            while isTruncated == True:
                listResponse = s3client.list_object_versions(
                    Bucket = bucket,
                    KeyMarker = lastKeyMarker,
                    VersionIdMarker = lastVersionIdMarker
                )

                isTruncated = listResponse["IsTruncated"]

                if isTruncated == True:
                    lastKeyMarker = listResponse["NextKeyMarker"]
                    lastVersionIdMarker = listResponse["NextVersionIdMarker"]

                if "Versions" in listResponse:
                    for obj in listResponse["Versions"]:
                        objInfo = {
                            "Key": obj["Key"],
                            "VersionId": obj["VersionId"]
                        }
                        workingList.append(objInfo)

                if "DeleteMarkers" in listResponse:
                    for obj in listResponse["DeleteMarkers"]:
                        objInfo = {
                            "Key": obj["Key"],
                            "VersionId": obj["VersionId"]
                        }
                        workingList.append(objInfo)

            ### ===== DELETION SECTION =====
            if len(workingList) > 0:
                chunkSize = 1000
                chunks = (len(workingList) - 1) // chunkSize + 1
                print('[CODE] ' + str(len(workingList)) + ' objects found. Processing in ' + str(chunks) + ' chunks of ' + str(chunkSize) + ' objects maximum per chunk')

                # Only 1000 objects can be deleted by "delete_objects" at a time. So we have to loop through our list and delete in batches. This is
                # done by calculating "chunks" to process
                for i in range(chunks):
                    batchList = workingList[i*chunkSize:(i+1)*chunkSize]
                    deleteResponse = s3client.delete_objects(
                        Bucket = bucket,
                        Delete = {
                            "Objects": batchList,
                        }
                    )
                print('[CODE] Total Files Deleted: ' + str(len(workingList)))
            else:
                print('[CODE] No objects found in bucket')

        # Use cfnresponse module to send the "Success" or "Failure" to CloudFormation
        sendResponseCfn(event, context, cfnresponse.SUCCESS)

    except Exception as e:
        logger.info("Exception: {}".format(e))
        sendResponseCfn(event, context, cfnresponse.FAILED)

def sendResponseCfn(event, context, responseStatus):
    responseData = {}
    responseData["Data"] = {}
    cfnresponse.send(event, context, responseStatus, responseData)