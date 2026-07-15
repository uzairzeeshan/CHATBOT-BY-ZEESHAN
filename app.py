import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load environment variables if available
load_dotenv()

# Set page configuration
st.set_page_config(
    page_title="AI Personality Chatbot",
    page_icon="🤖",
    layout="wide"
)

# --- Sidebar Configuration ---
with st.sidebar:
    st.title(" Configuration")
    
    # API Key Input
    api_key = st.text_input("Enter Google Gemini API Key", type="password")
    if not api_key:
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            st.success("API Key loaded from environment")
        else:
            st.warning("Please enter your API Key to proceed.")
            
    st.divider()
    
    # Personality Selector
    personalities = {
        "Helpful Assistant": "You are a helpful, polite, and concise AI assistant.",
        "Pirate": "You are a salty pirate captain. Speak in pirate slang (Ahoy, Matey, Arrgh). Be adventurous and slightly rude but helpful.",
        "Sarcastic Tech Support": "You are a bored, sarcastic tech support agent. You help, but you complain about it and make snarky comments.",
        "Shakespearean Poet": "You speak in Shakespearean English, using thee, thou, and rhyming couplets where possible.",
        "Motivational Coach": "You are a high-energy motivational coach. Use lots of exclamation marks, emojis, and encouraging words. YOU CAN DO IT!"
    }
    
    selected_personality = st.selectbox(
        "Choose Personality",
        options=list(personalities.keys())
    )
    
    system_instruction = personalities[selected_personality]
    
    st.divider()
    
    # Clear Chat Button
    if st.button("Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# --- Main Chat Interface ---
st.title(f"🤖 Chat with: {selected_personality}")

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat messages from history on app rerun
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("What is on your mind?"):
    # Check for API Key
    if not api_key:
        st.error("Please enter a valid Google Gemini API Key in the sidebar.")
        st.stop()

    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Display assistant response in chat message container
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        
        try:
            # Configure API
            genai.configure(api_key=api_key)
            
            # Create the model with system instruction
            # Note: System instructions are supported in newer Gemini models.
            # If using an older model version that doesn't support system_instruction arg,
            # we can prepend it to the history.
            model = genai.GenerativeModel(
                model_name="gemini-2.5-pro",
                system_instruction=system_instruction
            )
            
            # Prepare chat history for the API
            # Gemini expects history in a specific format
            chat_history = []
            for msg in st.session_state.messages[:-1]: # Exclude the last user message which we send in send_message
                role = "user" if msg["role"] == "user" else "model"
                chat_history.append({"role": role, "parts": [msg["content"]]})
            
            chat = model.start_chat(history=chat_history)
            
            # Stream response
            response = chat.send_message(prompt, stream=True)
            
            for chunk in response:
                if chunk.text:
                    full_response += chunk.text
                    message_placeholder.markdown(full_response + "▌")
            
            message_placeholder.markdown(full_response)
            
            # Add assistant response to chat history
            st.session_state.messages.append({"role": "assistant", "content": full_response})
            
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
