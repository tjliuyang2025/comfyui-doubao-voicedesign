"""
火山引擎音色设计 ComfyUI 节点
基于火山引擎豆包语音 - 音色设计 API
API文档: https://www.volcengine.com/docs/6561/2277844
"""

import os
import uuid
import time
import base64
import requests
import numpy as np
import folder_paths

# 获取 ComfyUI 输出目录
output_dir = folder_paths.get_output_directory()

# 在输出目录中创建音频子目录
audio_output_dir = os.path.join(output_dir, "voice_design")
if not os.path.exists(audio_output_dir):
    os.makedirs(audio_output_dir)


class VoiceDesignNode:
    """
    火山引擎音色设计节点
    通过文本提示词/图片提示来设计音色，并生成试听音频。
    """

    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "api_key": ("STRING", {
                    "default": "",
                    "tooltip": "火山引擎控制台获取的 API Key"
                }),
                "speaker_id": ("STRING", {
                    "default": "",
                    "tooltip": "唯一音色代号，需要在火山引擎控制台购买"
                }),
                "text": ("STRING", {
                    "multiline": True,
                    "default": "夜色渐浓，城市的灯火次第亮起，每个人都在为自己的生活奔波，从未停歇。",
                    "tooltip": "试听文本，限制 300 字"
                }),
                "text_prompt": ("STRING", {
                    "multiline": True,
                    "default": "女性，语速中等偏快，语调低沉有力",
                    "tooltip": "文本提示词，描述期望的音色特征，限制 200 字"
                }),
                "language": (["中文", "英文"], {
                    "default": "中文",
                    "tooltip": "语种选择"
                }),
            },
            "optional": {
                "image": ("IMAGE", ),
            }
        }

    RETURN_TYPES = ("STRING", "STRING", "INT",)
    RETURN_NAMES = ("audio_url", "speaker_id", "remaining_times",)

    # BA 环境声明：本节点不依赖 GPU，纯 API 调用
    BA_DEPEND_ENV = "support_cpu"

    FUNCTION = "run_voice_design"
    CATEGORY = "Audio/VoiceDesign"

    def run_voice_design(self, api_key, speaker_id, text, text_prompt, language, image=None):
        """
        调用火山引擎音色设计 API
        """
        # 参数校验
        if not api_key.strip():
            raise ValueError("请填写 API Key！可在火山引擎控制台获取。")
        if not speaker_id.strip():
            raise ValueError("请填写 Speaker ID！需要在火山引擎控制台购买。")
        if not text.strip():
            raise ValueError("试听文本不能为空！")
        if len(text) > 300:
            raise ValueError(f"试听文本超过 300 字限制（当前 {len(text)} 字）")
        if text_prompt and len(text_prompt) > 200:
            raise ValueError(f"文本提示词超过 200 字限制（当前 {len(text_prompt)} 字）")

        # 构建 prompt
        prompt = {}
        if text_prompt.strip():
            prompt["text_prompt"] = text_prompt.strip()

        # 如果有图片输入，转换为 base64
        if image is not None:
            image_base64 = self._image_to_base64(image)
            prompt["image_prompt"] = {
                "image_bytes": image_base64
            }

        # 如果 prompt 为空，报错
        if not prompt:
            raise ValueError("文本提示词和图片提示至少需要填写一个！")

        # 语种映射
        language_map = {"中文": 0, "英文": 1}
        lang_code = language_map.get(language, 0)

        # 构建请求
        url = "https://openspeech.bytedance.com/api/v3/tts/voice_design"
        headers = {
            "Content-Type": "application/json",
            "X-Api-Key": api_key.strip(),
            "X-Api-Request-Id": str(uuid.uuid4()),
        }
        payload = {
            "speaker_id": speaker_id.strip(),
            "text": text.strip(),
            "prompt": prompt,
            "language": lang_code,
        }

        # 发送请求
        print(f"[VoiceDesign] 正在调用音色设计 API...")
        print(f"[VoiceDesign] Speaker ID: {speaker_id}")
        print(f"[VoiceDesign] 文本提示: {text_prompt}")

        try:
            response = requests.post(url, headers=headers, json=payload, timeout=120)
        except requests.exceptions.Timeout:
            raise RuntimeError("API 请求超时，请稍后重试。")
        except requests.exceptions.ConnectionError:
            raise RuntimeError("网络连接失败，请检查网络。")

        # 解析响应
        if response.status_code != 200:
            try:
                error_data = response.json()
                error_code = error_data.get("code", "未知")
                error_msg = error_data.get("message", "未知错误")
                raise RuntimeError(
                    f"API 调用失败！错误码: {error_code}, 错误信息: {error_msg}"
                )
            except ValueError:
                raise RuntimeError(
                    f"API 调用失败！HTTP 状态码: {response.status_code}"
                )

        result = response.json()

        # 提取结果
        status = result.get("status", 0)
        demo_audio = result.get("demo_audio", "")
        result_speaker_id = result.get("speaker_id", speaker_id)
        available_times = result.get("available_training_times", 0)

        status_map = {
            0: "未找到",
            1: "训练中",
            2: "成功",
            3: "失败",
            4: "已激活"
        }
        status_text = status_map.get(status, "未知")
        print(f"[VoiceDesign] 音色设计状态: {status_text}")
        print(f"[VoiceDesign] 剩余设计次数: {available_times}")

        # 如果状态为训练中，等待并轮询（最多等待 60 秒）
        if status == 1:
            print("[VoiceDesign] 音色正在训练中，等待完成...")
            for i in range(12):
                time.sleep(5)
                print(f"[VoiceDesign] 等待中... ({(i + 1) * 5}秒)")
                # 注意：音色设计 API 是一次性调用，不需要轮询
                # 如果返回训练中，需要用户后续再次调用
            print("[VoiceDesign] 音色仍在训练中，请稍后重新运行节点。")

        if status == 3:
            raise RuntimeError("音色设计失败！请检查提示词或重试。")

        # 如果成功且有音频 URL，下载音频
        audio_file_path = ""
        if demo_audio and status in [2, 4]:
            audio_file_path = self._download_audio(demo_audio, result_speaker_id)
            print(f"[VoiceDesign] 音频已保存: {audio_file_path}")

        return {
            "ui": {
                "text": (f"状态: {status_text} | 剩余次数: {available_times}",),
            },
            "result": (demo_audio, result_speaker_id, available_times,)
        }

    def _image_to_base64(self, image_tensor):
        """
        将 ComfyUI 的 IMAGE tensor 转换为 base64 字符串
        IMAGE tensor 格式: [batch, height, width, channels], 值范围 0-1
        """
        import io
        from PIL import Image

        # 取第一张图
        if len(image_tensor.shape) == 4:
            img_array = image_tensor[0].cpu().numpy()
        else:
            img_array = image_tensor.cpu().numpy()

        # 转换为 0-255 的 uint8
        img_array = (img_array * 255).clip(0, 255).astype(np.uint8)

        # 创建 PIL Image
        pil_image = Image.fromarray(img_array)

        # 转为 JPEG 的 base64
        buffer = io.BytesIO()
        pil_image.save(buffer, format="JPEG", quality=85)
        img_bytes = buffer.getvalue()

        return base64.b64encode(img_bytes).decode("utf-8")

    def _download_audio(self, audio_url, speaker_id):
        """
        下载音频文件到本地输出目录
        """
        try:
            response = requests.get(audio_url, timeout=60)
            if response.status_code == 200:
                timestamp = int(time.time())
                filename = f"voice_design_{speaker_id}_{timestamp}.mp3"
                filepath = os.path.join(audio_output_dir, filename)
                with open(filepath, "wb") as f:
                    f.write(response.content)
                return filepath
            else:
                print(f"[VoiceDesign] 音频下载失败，HTTP状态码: {response.status_code}")
                return ""
        except Exception as e:
            print(f"[VoiceDesign] 音频下载异常: {e}")
            return ""
