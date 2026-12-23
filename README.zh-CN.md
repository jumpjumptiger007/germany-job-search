# Germany Job Search

在德国找工作时，用已确认的职业经历评估岗位，并在本地私人工作区准备德语或英语申请材料。

[English](README.md) | [Deutsch](README.de.md) | **简体中文**

[许可证：MIT](LICENSE) [版本：1.1.0](docs/release-notes.md) [![CI：main](https://github.com/jumpjumptiger007/germany-job-search/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/jumpjumptiger007/germany-job-search/actions/workflows/ci.yml)

- 把已有简历作为私人求职档案的来源，也可以通过问答补充资料。
- 保存职位链接、识别重复职位，查看哪些要求有你的经历作为依据。
- 起草简历和求职信，检查 PDF，并在离线仪表板跟踪申请。

## 三步开始

1. **安装 Skill。** 把下面这句话发给你的 Agent，在需要时授权本地安装。等 Agent 确认 Skill 可用后，打开一个新的 Codex 会话。如果 Skill 安装在某个项目中，就在该项目里打开。

   > 请从 https://github.com/jumpjumptiger007/germany-job-search 安装 Germany Job Search。按 Agent 辅助安装指南操作，环境允许时配置 PDF 生成，并检查 Skill 和本地工具是否可用。请保留已有的私人工作区。

2. **建立档案。** 没有简历也能开始。发送下方这句话，再按提示提供一个目标岗位或地区。你可以在对话中补充经历，也可以用已有简历辅助录入并分组确认。

   > $germany-job-search 帮我开始找德国的工作。我没有简历。

   换到新会话时，选择该 Skill 并说「继续建档」。如果私人工作区在自选文件夹里，告诉 Agent 要用哪个文件夹。它会说明已保存的信息、还待确认的内容和下一步。

3. **开始找工作。** 试试「我想找慕尼黑的全职、混合办公数据分析岗位，请帮我找合适的职位」。已有私人工作区时，Skill 会自动录入已核实、仍开放的入围岗位，去重并刷新看板。还没有工作区时，会先展示候选岗位，并引导你创建工作区。如果宿主无法浏览网页，可以粘贴职位链接和原文。

## 职位看板

在看板上审阅新岗位，然后对 Agent 说「跳过上一轮候选名单中的第 2 和第 4 条」，即可批量更新。已跳过的岗位保留在历史记录里，再次搜到时沿用原状态。如果只想预览，说「只给我看看结果」即可，岗位记录和看板都不会写入更新。

你可以按岗位名称或城市搜索，筛选本轮新增或申请状态，并打开分析和申请材料。截图来自虚构工作区。

通过待办队列查看哪些岗位需要复核、评分、准备材料、申请或跟进。使用 **Language／Sprache** 在英语和德语之间切换。已确认资料足以判断所有必需条件时，Skill 自动给优先岗位评分。看板分别显示已发现的差距和证据不足的要求，刷新时保留最近一轮的新增标记。

![离线职位看板，包含两个虚构岗位、匹配评分和状态筛选](docs/images/dashboard.webp)

## 简历预览

三套 A4 版式均支持德语和英语。下方预览使用虚构资料。

| Classic | Engineering Resumes | Engineering Classic |
| --- | --- | --- |
| [![Classic 预览](docs/images/classic.webp)](docs/images/classic.webp) | [![Engineering Resumes 预览](docs/images/engineeringresumes.webp)](docs/images/engineeringresumes.webp) | [![Engineering Classic 预览](docs/images/engineeringclassic.webp)](docs/images/engineeringclassic.webp) |

## 可以这样问

- “用我已确认的经历评估这条职位，告诉我有哪些差距。”
- “为慕尼黑这个岗位起草德语简历和求职信，把两份 PDF 给我审阅。”
- “我确认刚才展示的简历和求职信。”
- “我今天已提交申请，请记录并更新看板。”

## 运行条件与限制

已在 macOS 的 Codex CLI 中验证安装、建档和首次搜索。Agent 需要本地文件和命令权限，网页浏览和文档读取能力取决于宿主。PDF 由 RenderCV CLI 生成，独立的 RenderCV Skill 可用于高级排版。Windows、其他 Agent 宿主、DOCX 导入和真实 ATS 尚未验收。

## 隐私与人工控制

档案和申请记录保存在 Git 之外的私人工作区。申请材料只使用已确认的事实，由你审阅 PDF 并自行提交申请。宿主可能将输入和文档内容发送给模型服务提供商。

## 技术文档与贡献

参阅[手动安装](references/setup.md#manual-codex-setup)、[安装排查](references/setup.md#troubleshooting)、[工作区与工具](references/workspace.md)、[高级简历定制](references/materials.md)、[验收记录](docs/validation.md)和[发行说明](docs/release-notes.md)。

感谢 RenderCV、Typst、Career Ops 和 Agent Skills 社区。见[第三方来源及许可证](THIRD_PARTY.md)、[贡献指南](CONTRIBUTING.md)和 [MIT 许可证](LICENSE)。
