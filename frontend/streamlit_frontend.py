# import streamlit as st
# from langgraph_backend import chatbot
# from langchain_core.messages import HumanMessage

# # st.session_state -> dict -> 
# CONFIG = {'configurable': {'thread_id': 'thread-1'}}

# if 'message_history' not in st.session_state:
#     st.session_state['message_history'] = []

# # loading the conversation history
# for message in st.session_state['message_history']:
#     with st.chat_message(message['role']):
#         st.text(message['content'])

# #{'role': 'user', 'content': 'Hi'}
# #{'role': 'assistant', 'content': 'Hi=ello'}

# user_input = st.chat_input('Type here')

# if user_input:

#     # first add the message to message_history
#     st.session_state['message_history'].append({'role': 'user', 'content': user_input})
#     with st.chat_message('user'):
#         st.text(user_input)

#     response = chatbot.invoke({'messages': [HumanMessage(content=user_input)]}, config=CONFIG)
    
#     ai_message = response['messages'][-1].content
#     # first add the message to message_history
#     st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
#     with st.chat_message('assistant'):
#         st.text(ai_message)





import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import HumanMessage
import tempfile
import os
from parser import EnhancedResumeParser  

# Configuration
CONFIG = {'configurable': {'thread_id': 'thread-1'}}

# Initialize session state(RAM state save hobe)
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'uploaded_files' not in st.session_state:
    st.session_state['uploaded_files'] = []

if 'pdf_content' not in st.session_state:
    st.session_state['pdf_content'] = ""

# Sidebar for file upload
with st.sidebar:
    st.header("📄 PDF Upload")
    
    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type="pdf",
        accept_multiple_files=True,
        help="Upload PDF files to analyze their content"
    )
    
    if uploaded_files:
        if st.button("Process PDFs"):
            pdf_texts = []
            
            with st.spinner("Processing PDF files..."):
                for uploaded_file in uploaded_files:
                    # Create a temporary file
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_file_path = tmp_file.name
                    
                    try:
                        # Parse the PDF using your parser.py
                        pdf_text = EnhancedResumeParser(tmp_file_path)
                        pdf_texts.append(f"Content from {uploaded_file.name}:\n{pdf_text}")
                        
                    except Exception as e:
                        st.error(f"Error processing {uploaded_file.name}: {str(e)}")
                    
                    finally:
                        # Clean up temporary file
                        os.unlink(tmp_file_path)
                
                if pdf_texts:
                    st.session_state['pdf_content'] = "\n\n".join(pdf_texts)
                    st.session_state['uploaded_files'] = [f.name for f in uploaded_files]
                    st.success(f"Successfully processed {len(uploaded_files)} PDF file(s)!")
    
    # Display uploaded files
    if st.session_state['uploaded_files']:
        st.subheader("📋 Uploaded Files:")
        for filename in st.session_state['uploaded_files']:
            st.write(f"• {filename}")
        
        if st.button("Clear Files"):
            st.session_state['uploaded_files'] = []
            st.session_state['pdf_content'] = ""
            st.rerun()

# Main chat interface
st.title("🤖 Chatbot with PDF Support")

# Display conversation history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

# Chat input
user_input = st.chat_input('Type here or upload PDFs to analyze...')

if user_input:
    # Add user message to history
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    # Prepare the message with PDF context if available
    message_content = user_input
    if st.session_state['pdf_content']:
        message_content = f"""PDF Content Context:
{st.session_state['pdf_content']}

User Question: {user_input}"""

    # Get response from chatbot
    with st.spinner("Thinking..."):
        response = chatbot.invoke(
            {'messages': [HumanMessage(content=message_content)]}, 
            config=CONFIG
        )
    
    ai_message = response['messages'][-1].content
    
    # Add assistant message to history
    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})
    with st.chat_message('assistant'):
        st.text(ai_message)