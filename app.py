from smolagents import launch_gradio_demo
from typing import Optional
from tool import VisitWebpageMDTool

tool = MarkPageDown()

launch_gradio_demo(tool)
