# 科研组会与学术报告

把论文、实验结果或进展草稿整理成一场能讲清楚的报告。这个 Codex Skill 适合生物医学组会、Journal Club 和会议口头报告，默认制作**可编辑的英文 PowerPoint**，并在每页备注中写入**中文讲稿**。

![可编辑模板的三个实际页面，分别展示观察、效应估计和竞争性假设](assets/preview.png)

[下载三页 PowerPoint 模板](https://raw.githubusercontent.com/oxoxoxbadox/scientific-lab-meeting-slides/main/assets/layouts.pptx) · [查看故事板](assets/storyboard.md) · [阅读完整 Skill](SKILL.md)

## 安装与第一次使用

将仓库克隆到个人 Skills 目录，在项目里新开一个 Codex 对话。

```sh
mkdir -p ~/.agents/skills
git clone https://github.com/oxoxoxbadox/scientific-lab-meeting-slides.git ~/.agents/skills/scientific-lab-meeting-slides
```

附上论文或自己的研究材料，告诉 Codex 听众和时长。例如：

> 使用 $scientific-lab-meeting-slides，帮我把这篇论文做成 12 分钟的 Journal Club。听众熟悉肿瘤免疫，但第一次接触这项技术。先给我故事板，标明每页要回答的问题和对应的原文图号。

## 你会依次看到什么

| 阶段 | 拿到的内容 | 审阅时看什么 |
| --- | --- | --- |
| 故事板 | 每页的标题、核心图、时间与转场 | 单看标题，能否理解作者为什么做下一项实验？ |
| 三页样张 | 开场观察、关键结果、机制或未解问题，配中文口播 | 图中的点代表谁？哪项比较支持标题？ |
| 完整报告 | 可编辑 PPTX、PDF 预览和逐页讲稿 | 放映时能否看清图？关键数值和结论能否回到原始来源？ |

## 按需取用

- **做数据页**时，用[数据与引用核查表](references/evidence.md)逐项对照分母、单位、比较方向与不确定性。
- **调整版式**时，查看[字号、配色与图形说明](references/design.md)。叙事设计参考了 [MIT/Broad Communication Lab 的 Slideshow 指南](https://mitcommlab.mit.edu/broad/commkit/slideshow/)。
- **交付前**，按[逐页渲染说明](references/qa.md)使用 Keynote 或 LibreOffice 检查。渲染脚本需要 Python、python-pptx 和 Poppler。
