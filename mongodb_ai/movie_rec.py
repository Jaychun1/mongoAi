import pymongo
import requests
import os
from dotenv import load_dotenv

load_dotenv()


client = pymongo.MongoClient(os.environ["MONGO_URI"])
db = client.sample_mflix
collection = db.movies

print("Connected to MongoDB", collection.find_one())
print("Connected to MongoDB", collection.find().limit(10))

hf_token = 'HF_TOKEN'
embedding_url = 'EMBEDDING_URL'
def generate_embedding(text: str) -> list[float]:

  response = requests.post(
    embedding_url,
    headers={"Authorization": f"Bearer {hf_token}"},
    json={"inputs": text})

  if response.status_code != 200:
    raise ValueError(f"Request failed with status code {response.status_code}: {response.text}")

  return response.json()

for doc in collection.find({'plot':{"$exists": True}}).limit(50):
  doc['plot_embedding_hf'] = generate_embedding(doc['plot'])
  collection.replace_one({'_id': doc['_id']}, doc)

query = "imaginary characters from outer space at war"

results = collection.aggregate([
  {"$vectorSearch": {
    "queryVector": generate_embedding(query),
    "path": "plot_embedding_hf",
    "numCandidates": 100,
    "limit": 4,
    "index": "PlotSemanticSearch",
      }}
]);

for document in results:
    print(f'Movie Name: {document["title"]},\nMovie Plot: {document["plot"]}\n')