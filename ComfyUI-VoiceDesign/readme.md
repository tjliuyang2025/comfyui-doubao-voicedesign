# ComfyUI-VoiceDesign

基于**火山引擎豆包语音 - 音色设计 API** 的 ComfyUI 自定义节点插件。

通过文本提示词或图片提示来设计独特的音色，并自动生成试听音频。

## 功能特性

- ✅ 支持**文本提示词**描述期望音色（如"女性，语速中等偏快，语调低沉有力"）
- ✅ 支持**图片提示**（可选，通过图片描述期望的人物声音风格）
- ✅ 自动生成试听音频并下载到本地
- ✅ 支持中文和英文两种语种
- ✅ 适配 BA（ByteArtist）平台，支持 CPU 房间运行

## 前置条件

1. 需要在 [火山引擎控制台](https://console.volcengine.com/speech/new) 开通豆包语音服务
2. 获取 **API Key**
3. 获取 **Speaker ID**（需要在控制台购买音色设计资源包）

## 节点说明

### Voice Design (火山引擎音色设计)

| 参数 | 类型 | 是否必填 | 说明 |
|------|------|----------|------|
| api_key | STRING | 必填 | 火山引擎控制台获取的 API Key |
| speaker_id | STRING | 必填 | 唯一音色代号，需要在控制台购买 |
| text | STRING | 必填 | 试听文本，限制 300 字 |
| text_prompt | STRING | 必填 | 文本提示词，描述期望音色特征，限制 200 字 |
| language | COMBO | 必填 | 语种选择：中文/英文 |
| image | IMAGE | 可选 | 图片提示，用于描述期望的音色风格 |

### 输出

| 输出 | 类型 | 说明 |
|------|------|------|
| audio_url | STRING | 生成的试听音频 URL（1小时有效） |
| speaker_id | STRING | 音色 ID |
| remaining_times | INT | 剩余可设计次数 |

## 使用示例

1. 在 ComfyUI 中右键添加节点：`Audio/VoiceDesign` → `Voice Design (火山引擎音色设计)`
2. 填写你的 `api_key` 和 `speaker_id`
3. 输入试听文本和音色描述提示词
4. 运行工作流，节点将返回试听音频 URL

## 安装

将本插件文件夹放入 `ComfyUI/custom_nodes/` 目录下即可。

## API 文档

- [音色设计API 官方文档](https://www.volcengine.com/docs/6561/2277844)
- [控制台 API Key 管理](https://www.volcengine.com/docs/6561/2119699)
