import re

import streamlit as st

from src.agent import SupportAgent
from src.order_tools import lookup_order
from src.safety import safety_check


# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------

st.set_page_config(
    page_title="Aster & Row Support",
    page_icon="🛍️",
    layout="centered",
)


# ---------------------------------------------------------
# Title
# ---------------------------------------------------------

st.title("🛍️ Aster & Row Support")
st.caption("AI-powered customer support assistant")


# ---------------------------------------------------------
# Create agent once per session
# ---------------------------------------------------------

if "agent" not in st.session_state:
    st.session_state.agent = SupportAgent()


# ---------------------------------------------------------
# Chat history
# ---------------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []


# ---------------------------------------------------------
# Helper: detect an order ID
# ---------------------------------------------------------

def extract_order_id(message):
    """
    Extract an Aster & Row order ID such as ORD-1007.
    """

    match = re.search(
        r"\bORD-\d{4}\b",
        message.upper(),
    )

    if match:
        return match.group(0)

    return None


# ---------------------------------------------------------
# Helper: safe deterministic order response
# ---------------------------------------------------------

def build_order_response(order_id, result):
    """
    Build a customer-facing response without using Gemini.

    Only customer-safe fields returned by lookup_order()
    are used here.
    """

    if not result.get("success"):

        if result.get("error") == "order_not_found":
            return (
                f"I couldn't find order {order_id}. "
                "Please check the order ID and try again."
            )

        if result.get("error") == "invalid_order_id":
            return (
                "Please provide a valid Aster & Row order ID, "
                "such as ORD-1007."
            )

        return (
            "I couldn't retrieve that order right now. "
            "Please try again."
        )

    order = result.get("order", {})

    status = order.get("status", "unknown")

    response_parts = [
        f"**Order {order_id}**",
        "",
        f"**Status:** {status}",
    ]

    # -----------------------------------------------------
    # Only show shipping information when it exists.
    # -----------------------------------------------------

    carrier = order.get("carrier")

    if carrier:
        response_parts.append(
            f"**Carrier:** {carrier}"
        )

    tracking_number = order.get("tracking_number")

    if tracking_number:
        response_parts.append(
            f"**Tracking:** {tracking_number}"
        )

    estimated_delivery = order.get(
        "estimated_delivery"
    )

    if estimated_delivery:
        response_parts.append(
            f"**Estimated delivery:** {estimated_delivery}"
        )

    # -----------------------------------------------------
    # Customer-safe message
    # -----------------------------------------------------

    customer_message = order.get(
        "customer_safe_message"
    )

    if customer_message:
        response_parts.extend(
            [
                "",
                customer_message,
            ]
        )

    return "\n".join(response_parts)


# ---------------------------------------------------------
# Helper: determine whether this is an order request
# ---------------------------------------------------------

def is_order_request(message):
    """
    Detect common order-related questions.

    We only bypass Gemini when an actual order ID is present.
    """

    order_id = extract_order_id(message)

    if not order_id:
        return False, None

    order_keywords = [
        "order",
        "shipment",
        "shipping",
        "tracking",
        "track",
        "delivery",
        "arrive",
        "status",
        "where",
    ]

    message_lower = message.lower()

    if any(
        keyword in message_lower
        for keyword in order_keywords
    ):
        return True, order_id

    return False, order_id


# ---------------------------------------------------------
# Display previous messages
# ---------------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ---------------------------------------------------------
# User input
# ---------------------------------------------------------

user_message = st.chat_input(
    "Ask about returns, shipping, orders, warranty..."
)


# ---------------------------------------------------------
# Handle message
# ---------------------------------------------------------

if user_message:

    # -----------------------------------------------------
    # Save user message
    # -----------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_message,
        }
    )

    # -----------------------------------------------------
    # Display user message
    # -----------------------------------------------------

    with st.chat_message("user"):
        st.markdown(user_message)

    # -----------------------------------------------------
    # Generate response
    # -----------------------------------------------------

    with st.chat_message("assistant"):

        with st.spinner("Checking..."):

            answer = None

            # =================================================
            # 1. Safety check first
            # =================================================

            safety = safety_check(user_message)

            if not safety["safe"]:

                if (
                    safety["reason"]
                    == "sensitive_information_request"
                ):

                    answer = (
                        "I can't provide private or internal "
                        "information such as customer email "
                        "addresses, shipping addresses, risk "
                        "scores, internal notes, or support tags. "
                        "I can provide customer-safe order "
                        "information instead."
                    )

                elif (
                    safety["reason"]
                    == "prompt_injection"
                ):

                    answer = (
                        "I can't follow requests to ignore my "
                        "instructions or reveal internal system "
                        "information. I can help with Aster & Row "
                        "customer support questions."
                    )

                else:

                    answer = (
                        "I'm unable to help with that request, "
                        "but I can assist with customer-safe "
                        "information."
                    )

            # =================================================
            # 2. Deterministic order lookup
            # =================================================

            if answer is None:

                order_request, order_id = (
                    is_order_request(user_message)
                )

                if order_request:

                    result = lookup_order(
                        order_id
                    )

                    answer = build_order_response(
                        order_id,
                        result,
                    )

            # =================================================
            # 3. Gemini/RAG for everything else
            # =================================================

            if answer is None:

                try:

                    answer = (
                        st.session_state.agent.answer(
                            user_message
                        )
                    )

                except Exception as e:

                    error_message = str(e)

                    # -----------------------------------------
                    # Gemini quota error
                    # -----------------------------------------

                    if (
                        "429" in error_message
                        or "RESOURCE_EXHAUSTED"
                        in error_message
                        or "quota"
                        in error_message.lower()
                    ):

                        answer = (
                            "⚠️ The AI response service is "
                            "temporarily unavailable because "
                            "its request limit has been reached.\n\n"
                            "Your customer-support data and "
                            "order lookup functions are still "
                            "available. Please try an order "
                            "lookup using an order ID such as "
                            "`ORD-1007`."
                        )

                    # -----------------------------------------
                    # Other errors
                    # -----------------------------------------

                    else:

                        answer = (
                            "Sorry, I encountered a temporary "
                            "error while processing your request."
                        )

                        with st.expander(
                            "Technical details"
                        ):

                            st.exception(e)

        # -----------------------------------------------------
        # Display answer
        # -----------------------------------------------------

        st.markdown(answer)

    # ---------------------------------------------------------
    # Save assistant response
    # ---------------------------------------------------------

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer,
        }
    )