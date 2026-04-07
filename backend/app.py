import streamlit as st
from retriever import retrieve_context
from llm_generator import generate_response

# Configure the Streamlit page
st.set_page_config(
    page_title="Terminal | Bug Assistant Agalya",
    page_icon="💻",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom CSS for UI enhancements - Clean Modern Theme
st.markdown("""
<style>
    /* Global Background and Font */
    .stApp {
        background-image: linear-gradient(rgba(6, 78, 59, 0.75), rgba(16, 185, 129, 0.4)), url('https://images.unsplash.com/photo-1518770660439-4636190af475?auto=format&fit=crop&w=1974&q=80');
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
        color: #e7f5e9;
        font-family: 'Inter', 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        min-height: 100vh;
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Inter', sans-serif !important;
        color: #e4f7eb !important;
        font-weight: 700 !important;
        text-shadow: 0 1px 3px rgba(0,0,0,0.45);
    }
    
    h1 {
        background: linear-gradient(45deg, #10b981, #22c55e, #6ee7b7);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        border-bottom: none;
        padding-bottom: 20px;
        margin-bottom: 30px;
        font-size: 2.8rem !important;
        text-align: center;
        font-weight: 800 !important;
    }

    /* Input Field Styling */
    .stChatInputContainer {
        border-radius: 16px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        background: white;
        padding: 8px;
    }
    
    .stTextInput>div>div>input, .stChatInput>div>div>textarea {
        background: rgba(255,255,255,0.92);
        color: #0f3d24;
        border: 2px solid rgba(79, 209, 142, 0.85);
        font-family: 'Inter', sans-serif;
        border-radius: 12px;
        min-height: 60px !important;
        max-height: 120px !important;
        padding: 16px;
        font-size: 16px;
        transition: all 0.3s ease;
        box-shadow: inset 0 1px 3px rgba(0,0,0,0.15);
    }
    
    .stChatInput>div>div>textarea:focus {
        border-color: #10b981;
        box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.22), inset 0 1px 3px rgba(0,0,0,0.11);
        background: rgba(255,255,255,0.95);
    }
    
    /* Chat Messages */
    .stChatMessage {
        background: white !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 20px !important;
        margin-bottom: 24px;
        font-family: 'Inter', sans-serif !important;
        box-shadow: 0 4px 25px rgba(0,0,0,0.06);
        transition: all 0.3s ease;
        position: relative;
    }
    
    .stChatMessage:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 35px rgba(0,0,0,0.1);
    }
    
    /* Modify standard chat bubbles */
    [data-testid="stChatMessage"] {
        padding: 2.5rem;
    }

    /* Expander Container */
    .streamlit-expanderHeader {
        background: white;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        font-family: 'Inter', sans-serif;
        color: #374151 !important;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }
    
    .streamlit-expanderHeader:hover {
        background: #f8fafc;
        border-color: #3b82f6;
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.15);
    }

    /* Inline Code and Code Blocks */
    code {
        background: #f1f5f9 !important;
        color: #dc2626 !important;
        border-radius: 6px;
        padding: 0.3rem 0.6rem;
        font-family: 'JetBrains Mono', 'Fira Code', monospace;
        border: 1px solid #e2e8f0;
        font-size: 0.9em;
        font-weight: 500;
    }

    .stCodeBlock {
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        background: #f8fafc;
        box-shadow: inset 0 2px 4px rgba(0,0,0,0.05);
    }

    /* Spinner */
    .stSpinner>div>div {
        border-color: #10b981 transparent #10b981 transparent !important;
    }
    
    /* Miscellaneous text colors */
    .stMarkdown p {
        color: #e7f5e9 !important;
        line-height: 1.7;
        font-size: 16px;
    }
    
    /* Status messages */
    .stStatus {
        background: #eff6ff !important;
        border: 1px solid #3b82f6 !important;
        border-radius: 16px !important;
        color: #1e40af;
    }
    
    /* Buttons and interactive elements */
    .stButton>button {
        background: linear-gradient(135deg, #10b981 0%, #22c55e 100%);
        color: white;
        border: 1px solid #059669;
        border-radius: 12px;
        padding: 12px 24px;
        font-weight: 600;
        transition: all 0.3s ease;
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.4);
    }
    
    .stButton>button:hover {
        background: linear-gradient(135deg, #059669 0%, #16a34a 100%);
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(16, 185, 129, 0.5);
    }
    
    /* Hide top header line */
    header {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f5f9;
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #3b82f6, #06b6d4);
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #2563eb, #0891b2);
    }
    
    /* Agent expander special styling */
    .streamlit-expanderHeader:has-text("🤖 Agents Used in This Response") {
        background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
        border-color: #f59e0b;
    }
    
    .streamlit-expanderHeader:has-text("🤖 Agents Used in This Response"):hover {
        background: linear-gradient(135deg, #fde68a 0%, #fcd34d 100%);
        border-color: #d97706;
    }
    
    /* Subtle animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .stChatMessage {
        animation: fadeIn 0.5s ease-out;
    }
</style>
""", unsafe_allow_html=True)

st.title("🔧 Smart Bug Analyzer")
st.markdown("*AI-Powered Error Analysis with Multi-Agent Intelligence*")

# Agent Selection
st.markdown("### Choose Your Agent")
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🐛 Debug", key="debug", help="Analyze and fix bugs in your code"):
        st.session_state['mode'] = 'debugging'
        st.rerun()

with col2:
    if st.button("📚 Documentation", key="docs", help="Generate documentation for your code"):
        st.session_state['mode'] = 'documentation'
        st.rerun()

with col3:
    if st.button("📊 Report Generation", key="report", help="Create comprehensive reports"):
        st.session_state['mode'] = 'report_generation'
        st.rerun()

# Display current mode
mode = st.session_state.get('mode', None)
if mode:
    st.markdown(f"**Currently using:** {mode.replace('_', ' ').title()} Agent")
else:
    st.markdown("*Select an agent above to get started*")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input placeholders based on mode
placeholders = {
    'debugging': "~$ describe the bug to debug...",
    'documentation': "~$ paste code to document...",
    'report_generation': "~$ what report do you need?",
    None: "~$ input error trace here..."
}

# React to user input
if prompt := st.chat_input(placeholders.get(mode, "~$ input here...")):
    # Modify prompt based on mode
    if mode:
        prompt = f"Please focus on {mode}: {prompt}"
    
    # Display user message in chat message container
    st.chat_message("user").markdown(f"> {prompt}")
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": f"> {prompt}"})


    # Generate response
    try:
        with st.status("Processing execution context...", expanded=True) as status:
            # 1. Retrieve Context from Milvus
            st.write("🔄 Retrieving context from index...")
            contexts = retrieve_context(prompt)
            
            # 2. Generate LLM Output using Multi-Agent Pipeline
            final_response = ""
            agents_used = []
            for step_update in generate_response(prompt, contexts):
                if step_update["type"] == "status":
                    st.write(f"🔄 {step_update['message']}")
                elif step_update["type"] == "plan":
                    agents_used = step_update["agents"]
                elif step_update["type"] == "result":
                    final_response = step_update["message"]
            
            status.update(label="Processing complete!", state="complete", expanded=False)
            
        # 3. Display Assistant Response
        with st.chat_message("assistant"):
            st.markdown(final_response)
            
            # Show agents used
            if agents_used:
                with st.expander("🤖 Agents Used in This Response"):
                    st.markdown("**Multi-Agent Pipeline Executed:**")
                    for agent in agents_used:
                        st.markdown(f"- **{agent.replace('_', ' ').title()} Agent**")
            
            # Optional: Show retrieved contexts for debugging/transparency
            with st.expander("cat /var/log/retrieved_contexts.log"):
                if contexts:
                    for i, ctx in enumerate(contexts):
                        st.markdown(f"**[LOG ENTRY {i+1}]**\n```text\n{ctx}\n```")
                else:
                    st.markdown("`No context retrieved from index.`")
                    
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": final_response})
        
    except Exception as e:
        st.error(f"EXCEPTION DUMP: {str(e)}")

