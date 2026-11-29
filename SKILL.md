---
name: scientific-lab-meeting-slides
description: 科研 PPT、组会汇报、Journal Club、Research Progress、学术会议口头报告的首选制片流程。Create or revise editable biomedical research slides for an international graduate lab, from storyboard and sample slides to an English PPTX with Chinese speaker notes, checked data figures and Keynote previews. Follow an explicitly requested alternative format or workflow.
---

# Scientific lab meeting slides

把报告设计成听众能跟着判断的一串科学问题。默认英文投影片、逐页中文口播、可编辑 PPTX。先识别用户要审阅的阶段。对已有文稿以最新人工编辑版为底稿，局部修改沿用已批准的叙事和版式。

## 1 · Storyboard 审阅

从材料中确认听众、时长、他们已知道什么，以及结束时希望他们做出的一个判断。为每个主要结论定位实际测量和来源。有数据却缺少必要信息时，标出待核项；只有想法时，先做问题和预期读出的故事板。

用一条真实观察或具体矛盾引出研究动机，然后写出问题、假设会预测什么、哪项比较能检验它、实际结果和下一步。标题单独连读应能解释为什么需要下一项实验。一项失败的预测也可以成为叙事转折。

- **进展汇报**从当前证据能支持的最强结论倒推，结尾提出请课题组协助判断的问题。
- **Journal Club**按原文的关键图追踪作者的论证，注明图号，分别写作者主张、图中实际读数和汇报者的判断。
- **会议口头报告**围绕听众需要记住的一项贡献，保留决定其可信度的比较与限制；方法细节进入备用页。

每页填写 [storyboard 模板](assets/storyboard.md)。交付可审阅的标题链、核心图、时间和转场。默认等用户确认故事板再出样张；用户把两者安排为同一轮时，一并交付。沿用同一项目已有的有效确认。

## 2 · 代表页审阅

选能检验整套设计的三页：开场观察、最难讲清的结果、机制或未解问题。没有机制内容时用最关键的限制或决定页替代。用真实材料、最终字体和真正的 PPTX 导出器制作。对每页在备注写中文口播，渲染为大图，和样张一起交付。**待用户确认叙事与视觉后再扩展整套**。有修改意见就更新受影响的样张；明确要求直接制作整套时按用户指示执行。

以 [版式与作图说明](references/design.md) 和 [三页可编辑骨架](assets/layouts.pptx) 为视觉起点。已有制作环境可直接套用几何参数；Python 环境可复用 [原生图形组件](scripts/figures.py)。骨架中的占位内容全部换成项目材料。

## 3 · 整套制作与核验

按已批准的样张排版。每张证据页用一句有边界的英文判断作标题，图在视觉上回答它。下结论前执行 [数据与引用核查](references/evidence.md)。正文保留会改变解读的限制，详细敏感性分析放在能回答具体提问的附录。

把口播写入每页 presenter notes，顺序为“上一页留下的问题 → 指向图中位置，解释点和轴 → 用普通中文讲清一个具体比较 → 可支持的判断及下一问”。让中文听众听懂一项估计代表什么。按实际时长试讲。需要独立讲稿时从同一份备注生成并核对页序。

用 [逐页渲染与修正流程](references/qa.md) 核查导出的最终文件。发现排版缺陷就改源、重建并复查；保留用户最新手改。在交付说明中交代正文页数、实际测试的播放器和仍待确认的科学信息。常规完整包包括 PPTX、PDF 预览、中文讲稿、可复建的绘图源和源数据索引；可由同一来源导出所需矢量图。阶段性请求只交该阶段的成果。
