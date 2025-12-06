import argparse
import params
from pymongo import MongoClient
from langchain.vectorstores import MongoDBAtlasVectorSearch
from langchain.embeddings.openai import OpenAIEmbeddings
from langchain.llms import OpenAI
from langchain.retrievers import ContextualCompressionRetriever
from langchain.retrievers.document_compressors import LLMChainExtractor
import warnings
import boto3
from langchain.docstore.document import Document
from langchain.embeddings import BedrockEmbeddings
from langchain.llms.bedrock import Bedrock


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

# Filter out the UserWarning from langchain
warnings.filterwarnings("ignore", category=UserWarning, module="langchain.chains.llm")

# Process arguments
parser = argparse.ArgumentParser(description='Atlas Vector Search Demo')
parser.add_argument('-q', '--question', help="The question to ask")
args = parser.parse_args()

if args.question is None:
    # Some questions to try...
    query = "How much could I borrow?"
    #query = "is it regulated by authority?"
    #query = "how can I build by credit score?"
    #query = "what Barclaycard offers are there?"

else:
    query = args.question

print("\nYour question:")
print("-------------")
print(query)

# Initialize MongoDB python client
client = MongoClient(params.mongodb_conn_string)
collection = client[params.db_name][params.collection_name1]

# initialize vector store
bedrock_embeddings = BedrockEmbeddings(model_id="amazon.titan-embed-text-v1",
                                       client=bedrock_client)


vectorStore = MongoDBAtlasVectorSearch(
    collection, bedrock_embeddings, index_name=params.index_name1
)

# perform a similarity search between the embedding of the query and the embeddings of the documents
# print("\nQuery Response:")
print("---------------")
docs = vectorStore.max_marginal_relevance_search(query, K=1)
print(docs[0])
#print(docs[0].metadata['title'])
#print(docs[0].page_content)

# Contextual Compression
params = {
    "temperature": 0.0,
    "topP": 1
}

llm = Bedrock(
    model_id="amazon.titan-text-express-v1",
    client=bedrock_client,
    model_kwargs=params,
)

#llm = OpenAI(openai_api_key=params.openai_api_key, temperature=0)
compressor = LLMChainExtractor.from_llm(llm)

compression_retriever = ContextualCompressionRetriever(
    base_compressor=compressor,
    base_retriever=vectorStore.as_retriever()
)

print("\nAI Response:")
print("-----------")
compressed_docs = compression_retriever.get_relevant_documents(query)
#print(compressed_docs[0].metadata['title'])
print(compressed_docs[0])
