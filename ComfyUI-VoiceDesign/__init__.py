"""
ComfyUI-VoiceDesign 插件
基于火山引擎豆包语音 - 音色设计 API，通过文本/图片提示词设计音色并生成试听音频。
"""

from .nodes import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS"]
