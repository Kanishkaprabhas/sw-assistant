from llm_generator import generate_response

if __name__ == "__main__":
    queries = [
        "Please generate documentation for my function def add(a, b): return a+b",
        "There is a bug when I try to run the code, it says IndexError."
    ]
    
    for query in queries:
        print(f"\n--- Testing Query: {query} ---")
        for step in generate_response(query, []):
            print(step)
