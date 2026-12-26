# Style Encyclopedia · 四 Skill 审计与优化（2026-12-26）

对照四个设计 skill 审计 `tools/template.html`（单文件静态工具：无构建链、无后端/账号/表单提交、移动端已修），结论分三类：**已实施**、**本来就合规（初扫误判，已核实）**、**不适用/暂缓并说明理由**。

来源 skill：
- Vercel `web-design-guidelines`（`vercel-labs/agent-skills`，规则在 `references/command.md`）
- Anthropic `frontend-design`（`anthropics/skills`）
- `taste-skill`（`Leonxlnx/taste-skill`）
- `ui-ux-pro-max`（`nextlevelbuilder/ui-ux-pro-max-skill`，SKILL + quick-reference + pro-rules）

## 已实施（本批，全部有测试锁定）

| 项 | 依据 | 证据/做法 |
|---|---|---|
| 可见键盘焦点 | Vercel focus、ProMax 无障碍#1 | 模板原只有 `#q:focus` 变边框色。新增全局 `:focus-visible` 2px 轮廓，搜索框保留柔和光圈替代 |
| 减动效 | Vercel、ProMax 动效#7、taste | 原模板 0 处 `prefers-reduced-motion`。新增媒体查询：关平滑滚动、过渡/动画瞬时完成，直达结果 |
| 跳过链接 | Vercel、ProMax 导航#9 | 新增「跳到主内容」链接 + `<main tabindex="-1">` |
| 条目行键盘可达 | Vercel 原生控件、ProMax#1 | 条目名由 `<span>` 改原生 `<button class=ename>`（样式不变），别名/变体由 `<span data-alias>` 改按钮；大类/子类标题可聚焦并响应 Enter/空格 |
| `aria-expanded` 状态同步 | Vercel、ProMax#1 | 补齐条目行、大类/子类标题、家族展开/收起、大纲箭头（带 `aria-label` 写明展开哪一级）、大纲开关按钮；行展开走就地切换时同步更新属性 |
| 焦点不丢失 | ProMax#1（键盘路径完整） | 展开/收起会重建 DOM，键盘焦点原会掉回 `<body>`。`toggleFam`/`toggleWithAnchor`/`buildDrawer` 三处重建后把焦点还给同一控件 |
| 搜索结果播报 | Vercel `aria-live` | 复制反馈的 toast 本就有 `aria-live`；新增 visually-hidden 的 `srCount`，搜索后播报「找到 N 条结果：风格 X · 修饰 Y · 题材 Z」 |
| 空态给出下一步 | Anthropic 文案、Vercel 错误文案 | 空结果文案补「或点上方『✕ 清除搜索回大纲』」，与已有示例词并列 |
| 搜索词进 URL | Vercel URL 状态、ProMax#9 深链接 | 输入搜索经 `replaceState` 同步 `?q=`（不刷历史栈），带 `?q=` 的链接打开直达结果，清空自动移除；`file://` 下静默失败。原有 `#e=` 条目深链保留 |
| 图片尺寸兜底防 CLS | Vercel 图片、ProMax 性能#3 | 初扫以为图片缺宽高——实际已有 `dim` 变量，但数据层 77/171 条（render 73 + keyword 4）没有 `w/h`。实测抽样 8 张 clio 缩略图统一 512×512、4 张 Commons 图约 3:2，故在 `shotImg` 对缺尺寸者按类型兜底（512² / 800×533），保留原有懒加载 |
| 触控目标 | ProMax 触控#2（已按移动 Web 折算） | 大纲箭头 22px → 桌面 28px / 粗指针 36px；复制等小按钮在粗指针与 ≤700px 下保证 34–40px 高；`touch-action: manipulation`、tap 高亮色、侧栏 `overscroll-behavior: contain` |
| iOS 输入缩放 | ProMax#5 | 移动端搜索框字号 16px，消除 iOS 聚焦自动放大 |
| 数字排版 | Vercel typography | 计数类（`.n/.cnt/.fc`）加 `tabular-nums`；标题加 `text-wrap: balance`；长省略号原本就在用 |
| 小字号底线 | ProMax 字体#6 | 关键信息小字（计数、别名行、变体行、小按钮）统一提到 12px；`.varline` 颜色 `#a0937a`（约 2.9:1）改 `--sub`（5.1:1）。`.chevsm` 的 11px 是箭头字形非文本，不计 |
| 对比度 | ProMax#1 | 实测：正文 ink 14.8:1、`--sub` 次级文本 4.7–5.1:1、强调 teal 5.5:1、amber 5.0:1 均达标；唯一不达标的 `.chevsm`（2.19:1）改用 `--sub` |
| 主题色/安全区 | Vercel | 新增 `theme-color #f6f4ef`、`color-scheme: light`、顶栏左右 `env(safe-area-inset-*)` 内边距、锚点跳转 `scroll-margin-top` |
| 英文不被机翻 | Vercel 无障碍/lang 的延伸 | 英文名与提示词段落加 `translate="no"`，避免浏览器整页翻译时把要复制的提示词改掉 |
| 图标按钮标签 | Vercel、ProMax#1/#4 | 回到顶部/关闭大纲等纯图标按钮补 `aria-label`；移动端参考图开关的 🖼 emoji 改为单字「图」文本字形 |
| 搜索框具体示例 | taste「从任务开始」、Anthropic 文案 | placeholder 由操作说明长句改为「搜索画风，如：水墨、cel shading、shuicai…」 |

## 本来就合规（初扫误判，经源码核实）

- 图片懒加载与真实宽高：94 张原作图有真实 `w/h` 且全部 `loading="lazy"`（见上表兜底项）。
- Toast 播报：已有 `role="status" aria-live="polite"`。
- 无 `transition: all`：全部过渡显式列属性。
- 标题层级：单 h1、h2 大类、h3 子类，无跳级。
- 空态/错误非道歉式：原本就是给方向的文案（本批仅补一句）。

## 不适用 / 暂缓（结合单文件静态工具约束）

- **列表虚拟化 / `content-visibility`**：DOM 约 360 条条目 + 家族磁贴，Lighthouse 性能仍 1.0、检索中位约 10 ms；且吸顶家族头与 `scrollToEl` 的定位计算依赖真实布局，跳过渲染的风险大于收益。将来若数据量级到万级再议。
- **家族磁贴整块可点**（ProMax 无障碍对键盘的要求）：磁贴内已有原生「展开」按钮作为键盘路径；把整块改为按钮会与该按钮形成重复 Tab 停靠点，故保留。鼠标用户仍可点整块。
- **`margin/left` 布局动画**（侧栏推开正文）：Vercel 建议只用 transform/opacity，但这是桌面端「侧栏常驻推开」的既有交互，改离散开关会动布局结构；已由 reduced-motion 媒体查询覆盖。
- **展开状态进 URL**：只同步搜索词与打开的条目（已有）；家族展开集合不进 URL，避免链接过长与状态膨胀。
- **Anthropic「AI 默认款」自检**：米白纸面色接近其点名的第①种默认套路，但本页题材即「百科纸面档案」，纸面是主题本身而非默认填充；serif 大标题套路亦不成立（页面标题为无衬线工具条）。结论：保留，不为避套路而改题材色。
- **taste-skill 的落地页结构规则**（主视觉、卡片三联等）：单页工具无营销首屏，不适用；其「控件紧贴结果、答案与证据成对」已由搜索结果头计数 + 行内详情体现。
- **ProMax 原生专属条**（安全区细节、震动、离线缓存等）：按其 pro-rules 自述折算为移动 Web 后取舍；Service Worker 对单文件离线可用无增量（页面本身即单文件），不引入。
- **正文 16px 基线**：ProMax 建议正文 ≥16px 为移动阅读优化；本页是高密度检索索引（条目名 13.5px、详情文 12–13px），整体放大将直接损害一屏信息量与既有测试断言的移动端首屏高度。不做全局放大，仅保证小字底线 12px 与输入框 16px。

## 验证（本批实施后实跑）

- `build.py --check` warnings=0；smoke 14/14
- `browser_ui` 44/44（新增 10 项：焦点样式/减动效 CSS、跳过链接存在、条目/标题/箭头键盘切换后焦点与 `aria-expanded`、`?q=` 同步与深链还原、 `srCount` 播报）
- `browser_p2` ALL PASS（含本地优先原作图、深链、回落）
- `browser_search` ALL PASS；搜索基准 170/170
- Lighthouse：accessibility / best-practices / seo 均 1.0
- 目视：桌面详情、移动端首屏截图无样式回退
