import pymongo
import datetime
import params
import  json

def groupbyQuery(mycollection, keys):
    dict= {}
    for key in keys:
        dict[key]="$"+key

    print(str(dict))
    agg_result= mycollection.aggregate(
        [{
            "$group" : {
                "_id" : {"cluster": "$cluster" , "product":"$product"} ,
                 "num_tutorial" : {"$sum" : 1}
                 }},
            { "$sort": {
                "_id": 1
            }}
        ])

    for i in agg_result:
        print(i)



# connect to your Atlas cluster
client = pymongo.MongoClient(params.mongodb_conn_string)
collection = client[params.db_name][params.collection_name]

print("now running query")
key=["cluster"]
groupbyQuery( collection, key)
