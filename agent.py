"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import call_model, list_tools, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list  # list of types.Content objects
    ai_calls: int
    steps: list  # list of step dicts
    tool_results: list  # list of {"name": str, "data": Any}
    reply: str
    usage: dict  # {input_tokens: int, output_tokens: int, total_tokens: int}


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Define the model node - calls the AI and updates state
    async def model_node(state: AgentState) -> AgentState:
        # Get the available tools
        tools = await list_tools(session)
        
        # Call the model with the conversation so far
        result = await call_model(state["conversation"], tools)
        
        # Update state: append the model's complete response to conversation
        new_conversation = state["conversation"] + [result["content"]]
        new_ai_calls = state["ai_calls"] + 1
        new_steps = state["steps"] + [ai_step(new_ai_calls, result)]
        new_reply = result["text"] if result["text"] else state["reply"]
        
        # Sum the token usage
        new_usage = {
            "input_tokens": state["usage"]["input_tokens"] + result["usage_metadata"]["input_tokens"],
            "output_tokens": state["usage"]["output_tokens"] + result["usage_metadata"]["output_tokens"],
            "total_tokens": state["usage"]["total_tokens"] + result["usage_metadata"]["total_tokens"],
        }
        
        return {
            "conversation": new_conversation,
            "ai_calls": new_ai_calls,
            "steps": new_steps,
            "tool_results": state["tool_results"],
            "reply": new_reply,
            "usage": new_usage,
        }
    
    # Define the tool node - calls requested tools and updates state
    async def tool_node(state: AgentState) -> AgentState:
        # Get the last message (the model's response with tool calls)
        last_content = state["conversation"][-1]
        
        # Extract tool calls from the last content's parts
        tool_calls = []
        for part in last_content.parts:
            if hasattr(part, 'function_call') and part.function_call:
                tool_calls.append(part.function_call)
        
        # Call each tool and collect results
        calls_and_results = []
        new_steps = list(state["steps"])
        new_tool_results = list(state["tool_results"])
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
            except Exception as e:
                result = e
            seconds = round(time.time() - start, 2)
            
            calls_and_results.append((call, result))
            new_steps.append(tool_step(call.name, result, seconds))
            new_tool_results.append({"name": call.name, "data": result})
        
        # Append the tool results to the conversation
        new_conversation = state["conversation"] + [tool_reply(calls_and_results)]
        
        return {
            "conversation": new_conversation,
            "ai_calls": state["ai_calls"],
            "steps": new_steps,
            "tool_results": new_tool_results,
            "reply": state["reply"],
            "usage": state["usage"],
        }
    
    # Define the routing function - decides where to go after model step
    def should_continue(state: AgentState) -> str:
        # Check if we've hit the AI call limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return "end"
        
        # Check if the last message has tool calls
        last_content = state["conversation"][-1]
        has_tool_calls = False
        for part in last_content.parts:
            if hasattr(part, 'function_call') and part.function_call:
                has_tool_calls = True
                break
        
        # Route to tools if requested, otherwise end
        return "tools" if has_tool_calls else "end"
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model", model_node)
    graph.add_node("tools", tool_node)
    graph.set_entry_point("model")
    graph.add_conditional_edges("model", should_continue, {"tools": "tools", "end": END})
    graph.add_edge("tools", "model")
    
    # Compile the graph
    compiled_graph = graph.compile()
    
    # Initialize the state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "ai_calls": 0,
        "steps": [],
        "tool_results": [],
        "reply": "",
        "usage": {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0},
    }
    
    # Invoke the graph
    final_state = await compiled_graph.ainvoke(initial_state)
    
    # Return the required fields
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["usage"]["input_tokens"],
        "output_tokens": final_state["usage"]["output_tokens"],
        "total_tokens": final_state["usage"]["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

