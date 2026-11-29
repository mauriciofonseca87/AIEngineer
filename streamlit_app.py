import streamlit as st

# Pages setup
# Chat to connect with the AI assistant
chatbot_page = st.Page(page = "views/chatbot.py", title = "Chat AI", icon="🤖", default=True)

# Show the context CAG
context_page = st.Page(page = "views/context.py", title = "Context", icon="📄")

# Navigation setup
pg = st.navigation( 
    {
    "FAQ": [chatbot_page],
    "Setup": [context_page]
    })

st.sidebar.text("Mauricio Fonseca - AI Engineer")

pg.run()