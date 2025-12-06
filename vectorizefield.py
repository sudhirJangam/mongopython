# https://python.langchain.com/docs/modules/data_connection/vectorstores/integrations/mongodb_atlas

from langchain.embeddings.openai import OpenAIEmbeddings
from langchain.document_loaders import WebBaseLoader
from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import MongoDBAtlasVectorSearch
from pymongo import MongoClient
import params
import boto3
from langchain.docstore.document import Document
from langchain.embeddings import BedrockEmbeddings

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


# Step 1: Load
urls = [
    "https://www.ucat.ac.uk/about-ucat/ucat-2025/#:~:text=The%20UCAT%20is%20changing.,compared%20to%20the%20other%20subtests.",
    "https://en.wikipedia.org/wiki/University_Clinical_Aptitude_Test",
    "https://en.wikipedia.org/wiki/2025_Women%27s_Cricket_World_Cup"

    #"https://www.barclays.co.uk/credit-cards/",
    #"https://www.barclays.co.uk/mortgages/options/"
]
#data = []
#for loader in loaders:
#    data.extend(loader.load())

# Step 2: Transform (Split)
text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=0, separators=[
    "\n\n", "\n", "(?<=\. )", " "], length_function=len)
docs = []
for url in urls:
    loader=WebBaseLoader(url)
    data=loader.load()
    lines = text_splitter.split_documents(data)
    print('Split into ' + str(len(lines)) + ' docs')
    for line in lines:
        curr_doc = Document(page_content = line.page_content, metadata = {"source": url})
        #curr_doc = Document(page_content = line.page_content)
        docs.append(curr_doc)

for doc in docs:
    print(doc)

# Step 3: Embed
# https://api.python.langchain.com/en/latest/embeddings/langchain.embeddings.openai.OpenAIEmbeddings.html
#embeddings = OpenAIEmbeddings(openai_api_key=params.openai_api_key)
bedrock_embeddings = BedrockEmbeddings(model_id="amazon.titan-embed-text-v2:0",
                                       client=bedrock_client)


# Step 4: Store
# Initialize MongoDB python client
client = MongoClient(params.mongodb_conn_string)
collection = client[params.db_name][params.knowledge_colection]

# Reset w/out deleting the Search Index
collection.delete_many({})

# Insert the documents in MongoDB Atlas with their embedding
# https://github.com/hwchase17/langchain/blob/master/langchain/vectorstores/mongodb_atlas.py
#docsearch = MongoDBAtlasVectorSearch.from_documents(
#    docs, bedrock_embeddings, collection=collection, index_name=params.index_name
#)
for doc in docs:
    embedding_vector =  bedrock_embeddings.embed_query(doc.page_content)
    mydict = { "source": doc.metadata['source'], "text":doc.page_content , "embvec": embedding_vector }
    x = collection.insert_one(mydict)


