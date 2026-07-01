from agentic_chatbot_backend import chatbot
from langchain_core.messages import HumanMessage, AIMessage
import streamlit as st
import uuid


# ========================= Thread Utilities =========================

def generate_thread_id():
    return str(uuid.uuid4())


def add_thread(thread_id, title="New Chat"):
    """
    Stores:
    {
        thread_id: title
    }
    """
    if thread_id not in st.session_state["chat_threads"]:
        st.session_state["chat_threads"][thread_id] = title


def reset_chat():
    st.session_state["thread_id"] = generate_thread_id()
    st.session_state["message_history"] = []
    add_thread(st.session_state["thread_id"])


def load_conversation(thread_id):

    state = chatbot.get_state(
        config={
            "configurable": {
                "thread_id": thread_id
            }
        }
    )

    return state.values.get("messages", [])


# ========================= Page =========================

st.title("Agentic Chatbot with LangGraph")


# ========================= Session State =========================

if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = generate_thread_id()

# thread_id -> title
if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"] = {}

add_thread(st.session_state["thread_id"])


# ========================= Sidebar =========================

st.sidebar.title("My Conversations")

if st.sidebar.button("➕ New Chat"):
    reset_chat()
    st.rerun()


threads = list(st.session_state["chat_threads"].items())

for thread_id, title in reversed(threads):

    if st.sidebar.button(
        title,
        key=thread_id
    ):

        st.session_state["thread_id"] = thread_id

        messages = load_conversation(thread_id)

        temp_messages = []

        for message in messages:

            if isinstance(message, HumanMessage):
                role = "user"

            elif isinstance(message, AIMessage):
                role = "assistant"

            else:
                continue

            temp_messages.append(
                {
                    "role": role,
                    "content": message.content
                }
            )

        st.session_state["message_history"] = temp_messages

        st.rerun()


# ========================= Chat =========================

for message in st.session_state["message_history"]:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


user_input = st.chat_input("Type here")


if user_input:

    # ---------- Give title to new conversation ----------
    if (
        st.session_state["chat_threads"][st.session_state["thread_id"]]
        == "New Chat"
    ):

        title = user_input.strip()

        if len(title) > 35:
            title = title[:35] + "..."

        st.session_state["chat_threads"][
            st.session_state["thread_id"]
        ] = title

    # ----------------------------------------------------

    st.session_state["message_history"].append(
        {
            "role": "user",
            "content": user_input,
        }
    )

    with st.chat_message("user"):
        st.markdown(user_input)

    CONFIG = {
        "configurable": {
            "thread_id": st.session_state["thread_id"]
        }
    }

    with st.chat_message("assistant"):

        ai_message = st.write_stream(

            message_chunk.content

            for message_chunk, metadata in chatbot.stream(
                {
                    "messages": [
                        HumanMessage(content=user_input)
                    ]
                },
                config=CONFIG,
                stream_mode="messages",
            )

            if isinstance(message_chunk, AIMessage)

        )

    st.session_state["message_history"].append(
        {
            "role": "assistant",
            "content": ai_message,
        }
    )