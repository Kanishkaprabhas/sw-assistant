from openai import OpenAI
from pymilvus import MilvusClient
from config import OPENAI_API_KEY, MILVUS_URI, MILVUS_TOKEN

# Initialize OpenAI Client for Embeddings
client_openai = OpenAI(api_key=OPENAI_API_KEY)

# Initialize Milvus Client for Vector DB
client_milvus = MilvusClient(uri=MILVUS_URI, token=MILVUS_TOKEN)
collection_name = "bug_reports"

def retrieve_context(query, top_k=3):
    """
    Retrieves the top_k most relevant bug reports from Milvus given a query.
    Converts the query to embeddings using OpenAI.
    """
    query_text = query.replace("\n", " ")
    
    try:
        # Generate embedding for the query using OpenAI
        res = client_openai.embeddings.create(input=[query_text], model="text-embedding-3-small")
        query_vector = res.data[0].embedding
        
        # Search Milvus
        search_res = client_milvus.search(
            collection_name=collection_name,
            data=[query_vector],
            limit=top_k,
            output_fields=["id", "error_message", "bug_description"]
        )
        
        contexts = []
        if search_res and len(search_res) > 0:
            for hit in search_res[0]:
                entity = hit.get('entity', {})
                error_msg = entity.get('error_message', '')
                bug_desc = entity.get('bug_description', '')
                context_str = f"Error: {error_msg}\nDescription: {bug_desc}"
                contexts.append(context_str)
                
        return contexts
    except Exception as e:
        print(f"Error retrieving context: {e}")
        return []
