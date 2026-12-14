# AI Yearbook · AI 年鉴

[English](README.md) · **简体中文**

**这一年，你和 ChatGPT 都聊了些什么？**

[**✨ 在线体验**](https://krumo.github.io/ai-yearbook/demo.html) · [**⬇️ 下载压缩包**](https://github.com/krumo/ai-yearbook/archive/refs/heads/main.zip) · [**🚀 快速开始**](#快速开始)

AI Yearbook 是我们为 ChatGPT Work 做的一个小工具。它能把你一年的聊天记录整理成一份年度报告，封面是一张可以分享的纪念卡。

[![「深夜发明家」年鉴卡片，左起为暗夜、纸本和色彩三种主题](examples/preview.png)](https://krumo.github.io/ai-yearbook/demo.html)

你和 ChatGPT 最晚聊到过几点？那天聊的又是什么？年鉴里除了这些统计，还有你反复提起的话题，以及一些差点忘了的聊天片段。

点上图就能试用。选「中文」，再点卡片播放六段动画。你也可以试试暗夜、纸本和色彩三种主题。

<details>
<summary>展开看动画预览（23 秒）</summary>

<p align="center">
  <img src="examples/demo.gif" width="360" alt="「深夜发明家」年度报告动画预览">
</p>

</details>

## 快速开始

如果你能在 ChatGPT Work 里使用 Skills，按下面三步就能生成第一份年鉴。

1. [下载压缩包](https://github.com/krumo/ai-yearbook/archive/refs/heads/main.zip)，不用解压。
2. 在 **ChatGPT Work** 里新建一个对话，上传刚下载的 ZIP 文件。
3. 把下面这句话发给 ChatGPT。

> 请安装附件里的 AI Yearbook，帮我做一份 2026 年的中文年度报告，保存成一个可以用浏览器直接打开的 HTML 文件。

收到文件后，用浏览器打开，点一下卡片就能播放。离线也能看。

如果已经装过，直接告诉 ChatGPT 你想回顾哪一年就好。

> 请用 AI Yearbook 帮我回顾一下 2026 年，用中文写。

## 工作原理

ChatGPT 会逐月查看聊天记录，统计活跃天数、聊天时间等信息。它还会把不同月份的对话串起来，看看一个项目从最初的想法到最后成形，前后聊了多久。

ChatGPT 有时找不到全部历史对话，所以报告里的聊天次数和活跃天数可能比实际少。

## 隐私与分享

AI Yearbook 在 ChatGPT Work 里运行。工具里没有追踪代码，你的聊天记录也不会发给我们。

我们会请 ChatGPT 在生成报告时跳过敏感话题。如果只想分享封面，截张图就好。完整的 HTML 文件里还包含中英文两个版本和卡片下方的来源说明，发给别人之前，建议都看一遍。

## 许可证

本项目采用 [MIT 许可证](LICENSE)。内置字体的许可协议见 [assets/fonts/](assets/fonts/)。
