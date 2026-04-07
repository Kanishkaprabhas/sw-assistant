import json
from groq import Groq
from config import GROQ_API_KEY
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

client = Groq(api_key=GROQ_API_KEY)

def call_llm(system_prompt, user_prompt, temperature=0.3, response_format=None):
    try:
        kwargs = {
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "model": "llama-3.1-8b-instant",
            "temperature": temperature,
            "stream": False,
        }
        if response_format == "json":
            kwargs["response_format"] = {"type": "json_object"}
            
        response = client.chat.completions.create(**kwargs)
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Error while communicating with Groq: {str(e)}")
        return f"Error: {str(e)}"

def orchestrator_agent(query):
    system_prompt = (
        "You are an Orchestrator Agent. Your job is to analyze the user's query and decide which specific agents need to be executed to fulfill the request. "
        "Available agents:\n"
        "1. query_understanding: For extracting intents, standardizing error terms, and explaining complex queries.\n"
        "2. code_analysis: For analyzing provided code or context, explaining how it works or what it does.\n"
        "3. debugging: For finding bugs in the code/context and suggesting fixes or root causes.\n"
        "4. documentation: For generating documentation, comments, or explanations for code or fixes.\n"
        "5. report_generation: For creating a final synthesized report if multiple steps are needed or a comprehensive answer is required.\n"
        "Return a JSON object with a single key 'agents' containing an ordered list of agent names to execute. "
        "Example output: {\"agents\": [\"code_analysis\", \"debugging\", \"report_generation\"]}\n"
        "Only select the agents absolutely necessary to fulfill the query."
    )
    user_prompt = f"User Query: {query}"
    
    response = call_llm(system_prompt, user_prompt, temperature=0.1, response_format="json")
    try:
        plan = json.loads(response)
        agents = plan.get("agents", ["report_generation"])
        if not isinstance(agents, list):
            agents = ["report_generation"]
        return agents
    except Exception as e:
        logger.error(f"Failed to parse orchestrator output: {response}")
        return ["report_generation"]

def query_understanding_agent(query):
    sys_prompt = "You are a Query Understanding Agent. Explain the user's intent clearly and standardize any error terminology found."
    return call_llm(sys_prompt, query)

def code_analysis_agent(query, contexts):
    context_text = "\n\n".join(contexts) if contexts else "No context provided."
    sys_prompt = "You are a Code Analysis Agent. Analyze the provided context against the query. Explain how the code works and highlight important parts."
    user_prompt = f"Context:\n{context_text}\n\nQuery: {query}"
    return call_llm(sys_prompt, user_prompt)

def debugging_agent(query, contexts, previous_analysis=""):
    context_text = "\n\n".join(contexts) if contexts else "No context provided."
    sys_prompt = "You are a Debugging Agent. Pinpoint the root cause of the bug described in the query and the context. Suggest a fix."
    user_prompt = f"Context:\n{context_text}\n\nPrevious Analysis:\n{previous_analysis}\n\nQuery: {query}"
    return call_llm(sys_prompt, user_prompt)

def documentation_agent(query, code_or_fix):
    sys_prompt = "You are a Documentation Agent. Generate clear documentation or docstrings for the provided code or fix."
    user_prompt = f"Query: {query}\n\nCode/Fix to document:\n{code_or_fix}"
    return call_llm(sys_prompt, user_prompt)

def report_generation_agent(query, contexts, agent_results):
    sys_prompt = "You are a Report Generation Agent. Synthesize the findings of the previous agents into a finalized, helpful response for the user. Do not mention the other internal agents."
    
    results_compiled = "\n\n".join([f"--- {name.replace('_', ' ').title()} ---\n{result}" for name, result in agent_results.items()])
    
    user_prompt = f"User Query: {query}\n\nAgent Findings:\n{results_compiled}\n\nGenerate the final response."
    
    if not agent_results:
        context_text = "\n\n".join(contexts) if contexts else "No context provided."
        user_prompt = f"Context:\n{context_text}\n\nUser Query: {query}\n\nGenerate the final response based on the context and query."
        
    return call_llm(sys_prompt, user_prompt)

def generate_response(query, contexts):
    """
    Generator that yields progress status and eventually the final response.
    """
    yield {"type": "status", "message": "Orchestrator Agent is analyzing the request..."}
    agent_plan = orchestrator_agent(query)
    yield {"type": "plan", "agents": agent_plan}
    yield {"type": "status", "message": f"Orchestrator selected plan: {', '.join(agent_plan)}"}
    
    agent_results = {}
    last_output = ""
    
    for agent in agent_plan:
        yield {"type": "status", "message": f"Running {agent.replace('_', ' ').title()} Agent..."}
        
        if agent == "query_understanding":
            res = query_understanding_agent(query)
        elif agent == "code_analysis":
            res = code_analysis_agent(query, contexts)
        elif agent == "debugging":
            res = debugging_agent(query, contexts, last_output)
        elif agent == "documentation":
            # Pass the previous step's output to documentation, or contexts if none
            target = last_output if last_output else "\n".join(contexts)
            res = documentation_agent(query, target)
        elif agent == "report_generation":
            res = report_generation_agent(query, contexts, agent_results)
        else:
            continue
            
        agent_results[agent] = res
        last_output = res
        
    # If the plan didn't end with report_generation, fallback to returning the last output
    if "report_generation" not in agent_plan and last_output:
        yield {"type": "result", "message": last_output}
    else:
        yield {"type": "result", "message": agent_results.get("report_generation", "Error generating final report.")}

