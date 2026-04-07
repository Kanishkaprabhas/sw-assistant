import pandas as pd
from sentence_transformers import SentenceTransformer
from pymilvus import MilvusClient
from config import MILVUS_URI, MILVUS_TOKEN

# Initialize local embedding model
model = SentenceTransformer('all-MiniLM-L6-v2')

def get_embedding(text):
    text = text.replace("\n", " ")
    return model.encode(text).tolist()

def main():
    df = pd.read_csv("data.csv")
    
    # Combine relevant columns for embedding
    df["document"] = df["error_message"].fillna("") + " " + df["bug_description"].fillna("") + " " + df["solution"].fillna("")
    
    print("Generating embeddings using SentenceTransformers (all-MiniLM-L6-v2)...")
    df["vector"] = df["document"].apply(get_embedding)
    
    dim = len(df["vector"].iloc[0])
    
    print(f"Connecting to Milvus at {MILVUS_URI}...")
    client_milvus = MilvusClient(uri=MILVUS_URI, token=MILVUS_TOKEN)
    collection_name = "bug_reports"
    
    if client_milvus.has_collection(collection_name):
        print(f"Dropping existing collection '{collection_name}'...")
        client_milvus.drop_collection(collection_name)
    
    print(f"Creating collection '{collection_name}' with dimension {dim}...")
    client_milvus.create_collection(
        collection_name=collection_name,
        dimension=dim,
        primary_field_name="id",
        id_type="int",
        vector_field_name="vector",
        auto_id=False
    )
    
    print("Preparing data for database insertion...")
    data_to_insert = []
    for idx, row in df.iterrows():
        data_to_insert.append({
            "id": int(row["bug_id"]),
            "vector": row["vector"],
            "error_message": row["error_message"],
            "bug_description": row["bug_description"]
        })
    
    print("Inserting data into Milvus...")
    res = client_milvus.insert(
        collection_name=collection_name,
        data=data_to_insert
    )
    
    print(f"Successfully inserted {res['insert_count']} records into Milvus/Zilliz collection '{collection_name}'.")

if __name__ == "__main__":
    main()