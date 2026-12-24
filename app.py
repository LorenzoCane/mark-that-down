from smolagents import CodeAgent, InferenceClientModel, FinalAnswerTool, GradioUI
from tool import PdfToMarkdownTool, WebpageToMarkdownTool

# MODEL
model = InferenceClientModel(      
    max_tokens=2096,
    temperature=0.5,
    model_id='Qwen/Qwen2.5-Coder-32B-Instruct',
    flatten_messages_as_text=True,
)

# AGENT
agent = CodeAgent(
    model=model,
    tools=[FinalAnswerTool(),
           PdfToMarkdownTool(), 
           WebpageToMarkdownTool()
    ],
    max_steps=6,
    instructions=(
        "Never print the full converted text: it is long and wastes tokens. "
        "Store it in a variable and pass it directly to final_answer in the same code block. "
        "If you need to check the result, print only its first 300 characters."
    )
)
    
# LAUNCH APP
GradioUI(agent, file_upload_folder="uploads", reset_agent_memory=True).launch()