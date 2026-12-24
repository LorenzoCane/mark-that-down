from smolagents import CodeAgent, InferenceClientModel, FinalAnswerTool, GradioUI
from tool import PdfToMarkdownTool, WebpageToMarkdownTool


# CUSTUM GRADIO_UI (no file as image)
class TextOnlyFilesUI(GradioUI):
    """
        GradioUI that passes file as path to the file not as image
    """
    
    def _process_message(self, message):
        text, _files = super()._process_message(message)   # original behavior
        return text, None                                  #no img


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
        "The output of webpage_to_markdown and pdf_to_markdown IS the final result. "
        "Call the right tool once and pass its output to final_answer in the same code block, "
        "for example: md = webpage_to_markdown(url=...); final_answer(md). "
        "Do not print the result, do not check or improve it, and never reimplement the tools yourself. "
        "Only if the tool returns an error message, explain it in final_answer or try the other tool."
    )
)
    
# LAUNCH APP
TextOnlyFilesUI(agent, file_upload_folder="uploads", reset_agent_memory=True).launch()