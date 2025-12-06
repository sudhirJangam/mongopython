import pymongo
import datetime
import params
import boto3
from langchain.docstore.document import Document
from langchain.embeddings import BedrockEmbeddings
from langchain.llms.bedrock import Bedrock
import  json


#add keys
ACCESS_KEY = "XXXX"
SECRET_ACCESS_KEY = "XXX"
AWS_REGION = "us-east-1"

bedrock_client = boto3.client(
    'bedrock-runtime',
    region_name=AWS_REGION,
    aws_access_key_id=ACCESS_KEY,
    aws_secret_access_key=SECRET_ACCESS_KEY
)

def reunquery( index, path):
    # define pipeline
    pipeline = [
    {
        '$vectorSearch': {
            'index': index,
            'path': path,
            'queryVector': embedding_vector,
            'numCandidates': 150,
            'limit': 2
        }
    }, {
        '$project': {
            '_id': 0,
            'complaint': 1,
            'cluster': 1,
            'score': {
                '$meta': 'vectorSearchScore'
            }
        }
    }
    ]

    # run pipeline
    result = collection.aggregate(pipeline)

    # print results
    for i in result:
        print(i)


"""
# initialize vector store
bedrock_embeddings = BedrockEmbeddings(model_id="amazon.titan-embed-text-v1",
                                       client=bedrock_client)

query = "How much could I borrow?"
query = "is it regulated by authority?"
embedding_vector =  bedrock_embeddings.embed_query(query)
"""

field = "I have disputed several accounts on my credit report with Equifax several times. I first disputed with the original creditors, XXXX, XXXX XXXX, and XXXX XXXX Solutions and after 3 letters did not receive any correspondence with proof. I sent copies of the letters and certified mail receipts to the credit bureau but they continue to verify these debts without copies of any proof with my signature. A statement of dispute was also never put on my credit report. Equifax only continues to update the accounts associated with these creditors"
body = json.dumps({
    "inputText": field,
    "dimensions": 512,
    "normalize": True
})

response = bedrock_client.invoke_model(
    body=body, modelId="amazon.titan-embed-text-v2:0", accept="application/json", contentType="application/json"
)

response_body = json.loads(response.get('body').read())
# connect to your Atlas cluster
client = pymongo.MongoClient(params.mongodb_conn_string)
collection = client[params.db_name][params.collection_name]
embedding_vector=response_body['embedding']

print("now searching complaint")
reunquery("vcomp_index","embeddings")

print("now searching center")
collection = client[params.db_name][params.collection_name1]
reunquery( "vclust_index","centerVec")