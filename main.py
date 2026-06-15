from openai import OpenAI
 
import json
 
openai_key = 'your-openai-key'
 
oai = OpenAI(api_key= openai_key)
tool_inputs = {}
user_query = "Who was the 2022 FIFA world cup winning captain and how many goals does he have currently?"
 
def get_response(user_query, tool_inputs ):
    prompt = f"""
            You are an expert at answering user queries by reasoning step by step and using the given tools to you
 
        LIST OF TOOLS
        ---------------------
            You have access to the following tools:
 
                - 'Search' : Enables google search and returns latest real time information
                - 'Calculator' : Envaluates math expressions and returns their answer
                - 'News' : Searches real time news using API's and extracts relevant news information.
 
           
       
        TOOL USAGE RULES
        ----------------------
            To use a tool, STRCITLY respond in this format and nothing else:
 
            {{"tool": "<tool name>", "input": "<input to the tool>"}}
 
                - Input is the subquery/ question that needs to be sent to the tool, in order to garner a response
                - You may break the inital user query down into sub parts and sequentially get the answer.
           
                STOP right after giving the above format as response, do not include/ generate any response. The tool input will be provided as input in the next messasge as:
               
                tool used : <tool name>
                tool input : <query that had gone into the tool>
                tool respone: <response from the tool>
 
            Example
            ---------
 
            - {{tool: search, input : who is the 2022 fifa world cup winning captain?}}
 
       
        FINAL RESPONSE
        ----------------------
 
            - A final response is when you're ABSOLUTELY sure that you have the answer to the user query
            - When you are sure of having a final answer, output it in this format:
 
                {{"tool": null, "final_response": "<answer to the user using all tool information>"}}
 
        OVERALL RULES
        ----------------------
 
            - Use one tool at a time ONLY.
            - Break the query down, as most most queries will have sub queries in them
            - STRICTLY DO NOT fabricate any information
            - STRCITLY DO NOT make up any new tools, use ONLY whats being given to you
            - If you know the answer with full confidence before hand and no tool is needed, go straight to final answer
            - current year we are in - 2026
 
       
        Here is the user query:
        {user_query}
 
        Here is the tools used and their response history, use this as history and to come up with the next step and next subquery for the tools.
        {tool_inputs}
    """
    response = oai.responses.create(
                                    model = "gpt-4.1-mini",
                                    input = prompt)
   
    return response.output_text
   
 
def run_agent(user_query, max_steps=10):
    history = []                                   # your tool_inputs, as a list of steps
 
    for _ in range(max_steps):
        output = get_response(user_query, history)
 
        try:
            parsed = json.loads(output.strip())
            print('this is parsed', parsed)
        except json.JSONDecodeError:
            return output.strip()                 
 
        if parsed.get("tool") is None:            
            return parsed.get("final_response", output)
 
        tool_name = parsed["tool"].lower()
        print(tool_name)
        tool_input = parsed["input"].lower()
 
        if tool_name in TOOLS:
            try:
                result = TOOLS[tool_name](tool_input)
            except Exception as e:
                result = f"Error: {e}"
        else:
            result = f"Error: unknown tool '{tool_name}'"
 
        history.append({
            "tool_used": tool_name,
            "tool_input": tool_input,
            "tool_response": result,
        })
 
    return "Stopped: hit max steps without a final answer."
 
def search_function(input):
    prompt = f"""Use the user query and create a appropriate response. Be as precise and apt as possible.
   
                user query: {user_query}
    """
 
    response = oai.responses.create(model = "gpt-5.1",
                                    input = prompt,
                                    tools = [{"type":"web_search"}])
    print(response.output_text)
    return response.output_text
 
def calculator_function():
    return "ya"
 
def news_function():
    return "yaaaa"
 
TOOLS = {
    "search": search_function,      
    "calculator": calculator_function,
    "news": news_function,
}
 
if __name__ == "__main__":
    user_query = "Who was the 2022 FIFA World Cup winning captain and how many goals does he have currently?" #this can have your user query in it. change before running 
    print(run_agent(user_query))
