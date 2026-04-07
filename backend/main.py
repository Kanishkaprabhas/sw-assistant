from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse
from pydantic import BaseModel
from typing import Optional
import json
from retriever import retrieve_context
from llm_generator import generate_response

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class QueryRequest(BaseModel):
    query: str
    mode: Optional[str] = None

@app.post("/api/query")
def process_query(body: QueryRequest):
    contexts = retrieve_context(body.query)
    
    def event_generator():
        # Modify the prompt if mode is provided, mirroring Streamlit
        prompt = body.query
        if body.mode:
            prompt = f"Please focus on {body.mode}: {prompt}"
            
        for step_update in generate_response(prompt, contexts):
            yield {
                "event": "message",
                "data": json.dumps(step_update)
            }
            
    return EventSourceResponse(event_generator())
