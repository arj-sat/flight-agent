import os
from dotenv import load_dotenv
from supabase import create_client
from datetime import date
from openai import OpenAI
import json

import gradio as gr


def search_flights(origin, destination, travel_date):
    print(f"TOOL: search_flights({origin}, {destination}, {travel_date})")
    response = (
        supabase.table("fares")
        .select("airline, origin, destination, stops, price, currency")
        .eq("origin", origin)
        .eq("travel_date", travel_date)
    )
    if destination:
        response = response.eq("destination", destination)
    return response.execute().data


def get_ticket_price(origin, destination, travel_date):
    flights = search_flights(origin, destination, travel_date)
    if not flights:
        return f"o flights found for that route and date"
    else:
        return json.dumps(flights)



def chat(message, history):
    today = date.today()

    if usage.get(today, 0) >= MAX_PER_DAY:
        return "The demo has reached today's limit. Please try again tomorrow."
    if len(message) > MAX_CHARS:
        return f"Please keep your message under {MAX_CHARS} characters."
    usage[today] = usage.get(today, 0) + 1

    history = [{"role": h["role"], "content": h["content"]} for h in history]
    messages = ([
        {"role": "system", "content": system_message}] + history
         + [{"role": "user", "content": message}])

    for _ in range(MAX_ROUNDS):
        response = openai.chat.completions.create(
            model=MODEL,
            messages=messages,
            reasoning_effort="none",
            tools=tools,
            tool_choice="auto"
        )

        # calling the tool

        #while response.choices[0].message.tool_calls:
        reply = response.choices[0].message
        
        if not reply.tool_calls:          # finished
            return reply.content
        messages.append(reply)

        for tool_call in reply.tool_calls:
            args = json.loads(tool_call.function.arguments)
            result = get_ticket_price(**args)
            messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": result})
        
        # response = openai.chat.completions.create(
        #     model=MODEL,
        #     messages=messages,
        #     reasoning_effort="none",
        #     tools=tools)

    return "Sorry, that needed too many requests to the model. Please ask a simpler question."



##limits on credit
MAX_PER_DAY = 15      # messages per day, all visitors together
MAX_ROUNDS = 5        # model calls per message
MAX_TOKENS = 500     # length of each model reply
MAX_CHARS = 800
usage = {} 

load_dotenv(override=True)
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_SECRET_KEY"))

openai_api_key = os.getenv('OPENAI_API_KEY')
if openai_api_key:
    print(f"OpenAI API Key exists and begins {openai_api_key[:8]}")
else:
    print("OpenAI API Key not set")


MODEL = "gpt-6-luna"
openai = OpenAI()

system_message = """
You are a helpful assistant for ZoomAirlines. Be short and polite.
Only use flight details returned by your tools, and never invent any.
If the user asks for the cheapest, give that one, if not give them options.
If they ask for all flights or options, list every one with airline,
route, date, stops and price. Provide the full name of the destination and arrival
cities from the airport codes. If they want a flexible ticket, add 150$ to the flight price
All flights are sample data.

You only help with flights and travel bookings for ZoomAirlines.
If asked about anything else, don't answer it. Reply that you can only
help with flights, and ask where they would like to go.
Greetings and thanks are fine to answer briefly.

You can only fetch or compare prices. You can't book tickets as it is disabled
"""

params = {name: {"type": "string"} for name in ["origin", "destination", "travel_date"]}


price_function = {
    "name": "get_ticket_price",
    "description":"Get all flights between two airport codes on a date, with airline, stops and price.  Pass destination as an "
            "empty string to get flights to ALL destinations." ,
    "parameters": {
        "type": "object",
        "properties": params,
        "required": list(params)},
}
tools = [{"type": "function", "function": price_function}]

CSS = """
.message-row .message.user, .message-row.user-row .message {
    background: #e8d5a3 !important; border-color: #e8d5a3 !important;   /* your messages: gold */
}
.message-row .message.bot, .message-row.bot-row .message {
    background: #ede9e3 !important; border-color: #ede9e3 !important;   /* Zoomie: off-white */
}
.message-row .message, .message-row .message * { color: #111111 !important; }   /* dark text */
.message-row .message code { background: #d8d3c8 !important; }
"""


welcome = "Hello, I'm Zoomie, the flight search assistant for Zoom Airlines. How can I help?"

with gr.Blocks(title="Zoomie") as demo:
    gr.ChatInterface(fn=chat, chatbot=gr.Chatbot(
        value=[{"role": "assistant", "content": welcome}], height=450))

port = os.getenv("PORT")
demo.launch(css= CSS, server_name="0.0.0.0" if port else "127.0.0.1",
            server_port=int(port or 7860))




    