"""
@author: Darth Veitcher
@title: Comfy DV Nodes
@nickname: DV Nodes
@description: ComfyUI nodes for local LLMs on Ollama and llama.cpp: chat, structured output and image input. Also Format String, Random Choice and Circuit Breaker utility nodes.
"""

if __package__:
    # ComfyUI, the Manager and the Registry load this folder as a package.
    # The nodes import without ComfyUI, so export them whenever that happens.
    from .src.comfydv import (  # ty: ignore[import-not-found]
        NODE_CLASS_MAPPINGS,
        NODE_DISPLAY_NAME_MAPPINGS,
    )
else:
    # Loaded as a plain module (for example by a test runner at the repo
    # root): the relative import has no parent package.
    NODE_CLASS_MAPPINGS = {}
    NODE_DISPLAY_NAME_MAPPINGS = {}

WEB_DIRECTORY = "./src/js"

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
