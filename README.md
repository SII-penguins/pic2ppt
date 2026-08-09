# Pic2PPT

Turn slide images into a fully editable PowerPoint deck with one short prompt.

用一句话，将 PPT 截图、渲染图或 PDF 页面逐页还原为可编辑 PowerPoint。

[**中文**](#中文) · [**English**](#english)

```mermaid
flowchart LR
    A["Slide images / PDF / reference PPTX"] --> B["Automatic persistent Goal"]
    B --> C["Split one page per turn"]
    C --> D["Restore one page per turn"]
    D --> E["Assemble, render and validate"]
```

## 中文

### 一句话使用

安装后，附上待处理的图片，然后输入：

```text
使用 $pic2ppt，把这些图片还原为可编辑 PPT
```

这句话就是完整执行契约。Pic2PPT 会自动：

- 识别附件、源图、PDF 及可选的参考 PPTX；
- 创建标准项目目录；
- 创建或恢复一个持久 Goal；
- 每个 Goal turn 严格只处理一页、一个阶段；
- 先逐页拆分全部页面，再逐页还原，最后合并与验证；
- 目标续跑时自动进入下一页，不需要反复输入“继续”。

### 核心能力

- **元素级拆分**：图形、色块、图标、箭头、框架、图表、照片和完整插图分别输出。
- **透明 PNG**：原生尺寸紧密裁切，保留抗锯齿和柔和阴影，检查白边、杂边、残影及透明通道。
- **可编辑文字**：版式文案从图像中剔除，还原时重建为独立文本框。
- **语义完整性**：照片、截图、图表和完整插图自带的文字保留在素材中，不误删或二次拆分。
- **参考 PPTX 恢复**：原图模糊或缺失时，优先从对应源 PPTX 取得高清图片、矢量图形、表格、图表和文字。
- **统一导航**：顶部和侧边导航使用统一对象组，只修改可编辑标签和激活状态。
- **坐标可追溯**：同时记录像素坐标、归一化坐标和 PPT 英寸坐标，输出 JSON 及 CSV 清单。
- **高强度 QA**：无文字重组图、contact sheet、alpha 诊断、溢出检查、素材数量校验、Office 渲染和独立视觉复核。

### 工作流

```text
接入源文件
  → 拆分 page_001 ... page_N
  → 还原 page_001 ... page_N
  → 合并最终 PPTX
  → 结构、字体、渲染和视觉 QA
```

默认项目结构：

```text
<project_root>/
├── 源/      # 页面图片、PDF、参考 PPTX
├── 素材/    # 按页保存独立 PNG、坐标及文字清单
├── 还原/    # 按页保存还原文件、QA 与最终 PPTX
└── work/    # 中间渲染和诊断文件
```

### 安装

```bash
git clone https://github.com/SII-penguins/pic2ppt.git
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills/pic2ppt"
cp -R pic2ppt/pic2ppt/. "${CODEX_HOME:-$HOME/.codex}/skills/pic2ppt/"
```

新建一个 Codex 任务，附上待处理图片，使用上面的一句话即可。

### 环境与限制

- 需要支持 Skills 和 Goals 的 Codex 环境。
- 建议安装 Office、WPS 或 LibreOffice 中的一种，用于真实渲染验证。
- 只有低清截图且没有参考 PPTX 时，完全不可辨认的文字和细节无法被可靠恢复；Pic2PPT 会记录不确定项，而不是编造内容。
- 技能本身不包含个人姓名、业务项目名称或用户绝对路径。

---

## English

### One-line usage

Attach the slide images and enter:

```text
Use $pic2ppt to restore these images as an editable PowerPoint deck
```

This sentence activates the complete execution contract. Pic2PPT automatically:

- discovers attachments, staged images, PDFs, and optional reference PPTX files;
- creates a standard project structure;
- creates or resumes one persistent Goal;
- processes exactly one page in one stage per Goal turn;
- splits every page first, restores every page next, and then assembles and validates the deck;
- advances through Goal continuations without requiring repeated “continue” prompts.

### Core capabilities

- **Element-level extraction:** Separate graphics, color blocks, icons, connectors, frames, charts, photos, and complete illustrations.
- **Clean transparent PNGs:** Tight native-size crops with preserved antialiasing and intentional shadows, plus halo and alpha diagnostics.
- **Editable layout text:** Remove layout copy from visual assets and rebuild it as independent editable text boxes.
- **Semantic integrity:** Preserve text that inherently belongs to screenshots, photos, charts, and complete illustrations.
- **Native PPTX recovery:** Reuse higher-quality images, vectors, tables, charts, and text from a matching reference deck.
- **Consistent navigation:** Reuse one canonical top/side navigation group across the restored deck.
- **Auditable geometry:** Record pixel, normalized, and PowerPoint-inch coordinates in JSON and CSV manifests.
- **Full QA:** Text-free recomposition, contact sheets, alpha diagnostics, overflow checks, asset counts, real-office rendering, and independent visual review.

### Workflow

```text
Ingest sources
  → split page_001 ... page_N
  → restore page_001 ... page_N
  → assemble final PPTX
  → structural, font, render, and visual QA
```

Default project layout:

```text
<project_root>/
├── 源/      # slide images, PDFs, optional reference PPTX
├── 素材/    # per-page PNG assets, coordinates, and text inventories
├── 还原/    # per-page restorations, QA, and the final PPTX
└── work/    # intermediate renders and diagnostics
```

### Installation

```bash
git clone https://github.com/SII-penguins/pic2ppt.git
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills/pic2ppt"
cp -R pic2ppt/pic2ppt/. "${CODEX_HOME:-$HOME/.codex}/skills/pic2ppt/"
```

Start a new Codex task, attach the source images, and use the one-line prompt above.

### Requirements and limitations

- A Codex environment with Skills and Goals support is required.
- Office, WPS, or LibreOffice is recommended for real presentation rendering and validation.
- If only a low-resolution screenshot is available and no reference PPTX exists, completely illegible text or missing detail cannot be recovered reliably. Pic2PPT records uncertainty instead of inventing content.
- The skill package contains no personal names, private project names, or user-specific absolute paths.

---

Maintainer: [SII-penguins](https://github.com/SII-penguins)

