from smolagents import CodeAgent, HfApiModel, FinalAnswerTool
from Gradio_UI import GradioUI
#custom tools
from tool import PdfToMarkdownTool, WebpageToMarkdownTool

# MODEL
model = HfApiModel(
    max_tokens=2096,
    temperature=0.5,
    model_id='Qwen/Qwen2.5-Coder-32B-Instruct',# it is possible that this model may be overloaded
    custom_role_conversions=None,
    flatten_messages_as_text=True,
)


agent = CodeAgent(
    model=model,
    tools=[FinalAnswerTool(),
           PdfToMarkdownTool(), 
           WebpageToMarkdownTool()
    ],
    max_steps=6,
)


GradioUI(agent, file_upload_folder="uploads").launch()