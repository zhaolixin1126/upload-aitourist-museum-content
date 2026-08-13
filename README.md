# 小苏伴你游博物馆内容上传 Skill 使用说明

Skill 名称：`upload-aitourist-museum-content`

Skill 目录：`skills/upload-aitourist-museum-content/`

适用后台：`https://online-guide.aitourist.net/`

## 1. 这个 Skill 能做什么

这个 Skill 用于把本地整理好的博物馆资料安全上传到“小苏伴你游”后台，也可以检查或修复已经上传的数据。

主要功能包括：

- 上传博物馆展厅。
- 上传展品名称、四位编号和图片。
- 把同一张展品图片分别上传到“缩略图URL”和“图片URL”。
- 上传博物馆简介，并将类型设置为“景点介绍”。
- 上传展品讲解词，并将类型设置为“展品介绍”。
- 优先使用“优化版讲解词”。
- 检查后台是否已有相同博物馆、展厅、展品或讲解内容，避免重复上传。
- 将展品编号整理为从 `0001` 开始的连续四位编号。
- 更换已经上传错误的展品图片。
- 修改编号后检查讲解内容是否仍与正确展品关联。
- 对照本地素材和后台数据进行逐项验收。

## 2. 使用前准备

开始正式上传前，需要满足以下条件：

1. 已经在浏览器中登录“小苏伴你游”后台。
2. 浏览器控制能力可用；如果使用 Chrome，需要安装并连接相应的浏览器扩展。
3. 已开启浏览器的“允许访问文件网址”权限。
4. 本地素材已经按博物馆、展厅和展品整理。
5. 图片格式为 PNG、JPG 或 JPEG。
6. 图片符合后台当前显示的大小限制。本次实测限制为 1 MB，但每次上传前仍应查看后台最新提示。
7. 电脑已安装 Python 3，以便运行素材清点脚本。

## 3. 安装 Skill

Codex 可以从仓库级或用户级目录发现本地 Skill。官方说明中，仓库级 Skill 放在 `.agents/skills`，用户级 Skill 放在 `$HOME/.agents/skills`。Codex 支持符号链接；如果修改后没有显示，可以重启 Codex。

### 方式一：使用 GitHub CLI 安装到当前项目（推荐）

GitHub CLI 2.90.0 及以上版本支持 `gh skill`。在目标项目中运行：

```bash
gh skill install zhaolixin1126/upload-aitourist-museum-content \
  upload-aitourist-museum-content \
  --agent codex \
  --scope project
```

这种方式只让当前项目及其子目录使用这个 Skill。

### 方式二：使用 GitHub CLI 安装为个人 Skill

```bash
gh skill install zhaolixin1126/upload-aitourist-museum-content \
  upload-aitourist-museum-content \
  --agent codex \
  --scope user
```

这种方式可以让本机不同项目使用这个 Skill。

安装前可以先预览 Skill 内容：

```bash
gh skill preview zhaolixin1126/upload-aitourist-museum-content \
  upload-aitourist-museum-content
```

### 方式三：克隆仓库并建立符号链接

适合本地开发和测试：

```bash
git clone https://github.com/zhaolixin1126/upload-aitourist-museum-content.git
mkdir -p .agents/skills
ln -s "$(pwd)/upload-aitourist-museum-content/skills/upload-aitourist-museum-content" \
  .agents/skills/upload-aitourist-museum-content
```

如果技能列表中没有出现它，重启 Codex 后再次检查。

## 4. 如何调用

### 显式调用

在 Codex 中输入 `$` 选择 Skill，或在提示词中直接写出名称：

```text
使用 $upload-aitourist-museum-content，检查“/素材目录”，然后把尚未上传的博物馆内容上传到小苏伴你游后台。正式上传前先报告素材问题和重复记录。
```

显式调用最稳定，适合正式上传或批量修改。

### 自动调用

直接描述与该 Skill 匹配的任务时，Codex 也可能自动选择它，例如：

```text
把这个文件夹里的博物馆展厅、展品图片和优化版讲解词上传到小苏伴你游后台，不要重复上传。
```

在 Codex CLI 或 IDE 扩展中，也可以使用 `/skills` 查看可用 Skill。官方说明支持通过 `$技能名` 显式调用，或由 Codex 根据 Skill 的 `description` 自动匹配。

## 5. 推荐的素材目录结构

### 有明确展厅

```text
素材根目录/
└── 山东/
    └── 某某博物馆/
        ├── 第一展厅/
        │   ├── 简介/
        │   │   ├── 讲解词_优化版.txt
        │   │   └── 图片/
        │   │       └── 展厅图片.jpg
        │   ├── 001_第一件展品/
        │   │   ├── 讲解词_优化版.txt
        │   │   └── 图片/
        │   │       └── 展品图片.jpg
        │   └── 002_第二件展品/
        │       ├── 讲解词_优化版.txt
        │       └── 图片/
        │           └── 任意文件名.jpeg
        └── 第二展厅/
            └── ...
```

### 没有明确展厅

```text
某某博物馆/
└── 未标注展厅/
    ├── 简介/
    │   ├── 讲解词_优化版.txt
    │   └── 图片/
    │       └── 博物馆图片.jpg
    ├── 001_第一件展品/
    │   ├── 讲解词_优化版.txt
    │   └── 图片/
    │       └── 图片.jpg
    └── 002_第二件展品/
        └── ...
```

遇到 `未标注展厅` 时，后台不会使用这个名称，而是创建一个与博物馆同名的展厅。

## 6. 讲解词选择规则

默认优先级如下：

1. 用户明确指定的优化版文件。
2. `讲解词_优化版.txt`。
3. 文件名中包含“优化版”的其他 TXT 文件。
4. 只有用户明确允许时，才使用普通 `讲解词.txt`。

“简介”目录中的讲解词用于博物馆或展厅介绍，上传类型为“景点介绍”；普通展品目录中的讲解词上传类型为“展品介绍”。

## 7. 上传前运行素材检查

清点脚本位于：

```text
skills/upload-aitourist-museum-content/scripts/audit_materials.py
```

### 严格检查

严格要求优化版讲解词：

```bash
python3 skills/upload-aitourist-museum-content/scripts/audit_materials.py "/素材根目录"
```

### 输出 JSON 清单

```bash
python3 skills/upload-aitourist-museum-content/scripts/audit_materials.py "/素材根目录" --json
```

JSON 清单包含：

- 博物馆名称。
- 本地展厅和后台展厅名称。
- 展品名称。
- 原文件夹编号。
- 建议上传编号。
- 讲解词路径。
- 图片路径和大小。
- 错误及警告。

### 允许普通讲解词回退

只有确认可以使用普通版时才运行：

```bash
python3 skills/upload-aitourist-museum-content/scripts/audit_materials.py "/素材根目录" --allow-plain
```

### 包含备份或待确认目录

默认会跳过路径名称中包含“备份”“待确认”“暂不上传”的目录。确实需要检查这些目录时：

```bash
python3 skills/upload-aitourist-museum-content/scripts/audit_materials.py "/素材根目录" --include-skipped
```

脚本返回值：

- `0`：未发现阻断上传的错误。
- `2`：目录不存在、没有发现博物馆，或存在必须处理的错误。

脚本负责清点结构、文件、编号和大小，不能代替人工检查图片内容是否正确、有无水印或方向是否正常。

## 8. Skill 的实际工作流程

调用后，Skill 会按以下顺序执行：

1. 找到用户指定的全部素材目录。
2. 运行素材清点脚本，生成上传清单。
3. 检查后台现有展厅、展品、编号、图片和讲解记录。
4. 遍历所有分页，避免只检查第一页造成重复上传。
5. 建立“新建、修改、跳过重复、等待确认”的逐项计划。
6. 先完整跑通一个样例，包括保存和重新打开验证。
7. 样例成功后分批上传其余内容。
8. 每件展品上传前再次核对博物馆、展厅、名称和编号。
9. 每件展品的图片分别上传到“缩略图URL”和“图片URL”。
10. 上传博物馆简介和展品讲解词。
11. 上传结束后重新读取后台，与本地清单逐项比较。
12. 报告成功数量、修改数量、跳过的重复项和未解决问题。

## 9. 后台字段对应关系

| 本地内容 | 后台位置 | 上传规则 |
| --- | --- | --- |
| 博物馆 | 景区 | 使用系统已有博物馆，不重复创建 |
| 展厅 | 景点管理 | 使用真实展厅名；无展厅时使用博物馆名 |
| 展品 | 展品管理 | 上传到对应博物馆和展厅 |
| 展品编号 | 展品管理 | 四位数字，从 `0001` 连续排列 |
| 展品图片 | 展品管理 | 同时上传缩略图和完整图片 |
| 博物馆简介 | 讲解内容管理 | 类型选择“景点介绍”，不选择展品 |
| 展品讲解词 | 讲解内容管理 | 类型选择“展品介绍”，选择准确展品 |
| 方言 | 讲解内容管理 | 默认“普通话”，除非用户另有要求 |

## 10. 常用提示词模板

### 完整上传一个素材目录

```text
使用 $upload-aitourist-museum-content 上传“/绝对路径/山东整理完成”中的博物馆内容。先检查素材和后台重复记录，使用优化版讲解词；无展厅时创建与博物馆同名的展厅。展品编号从0001连续排列，图片同时上传到缩略图和图片字段。先跑通一件并回查，确认无误后再继续批量上传。
```

### 增加一个新素材文件夹并避免重复

```text
使用 $upload-aitourist-museum-content 检查“/绝对路径/新增素材”。其中部分博物馆可能已经上传，遍历后台所有分页，不要重复创建展厅、展品或讲解内容。先给出待上传、待修改和跳过清单，再开始正式上传。
```

### 只检查，不修改后台

```text
使用 $upload-aitourist-museum-content 以只读方式检查“/绝对路径/素材”与后台是否一致。检查展厅、展品名称、编号、图片和讲解内容，但不要保存任何修改。
```

### 修正编号

```text
使用 $upload-aitourist-museum-content 检查某某博物馆的展品编号。把错误编号改为从0001开始的连续四位编号。修改前建立展品名称与新旧编号对照表；修改后检查每条讲解内容仍关联正确展品，不要删除重建展品。
```

### 更换错误图片

```text
使用 $upload-aitourist-museum-content，把“/绝对路径/某某博物馆”中整理好的图片替换到后台对应展品。按展品名称和编号双重核对，同时替换缩略图URL和图片URL。保存后逐件重新打开，确认两张图都已经变成持久服务器地址，不修改其他字段。
```

### 检查编号是否影响讲解内容

```text
使用 $upload-aitourist-museum-content 只读检查某某博物馆。确认修改展品编号后，讲解内容是否仍显示正确的展品名称；比较展品集合和展品介绍集合，并报告缺失、重复或错位记录。不要修改数据。
```

## 11. 哪些情况会暂停并询问用户

遇到以下情况时，Skill 不应擅自继续：

- 同一展品目录中有多张图片，无法判断主图。
- 后台存在“编号相同但展品名称不同”的冲突。
- 同名展品位于不同展厅，无法判断是不是重复数据。
- 只有普通讲解词，但用户要求必须使用优化版。
- 图片超过后台当前限制。
- 图片有明显水印、内容不相关或方向异常。
- 缺少博物馆简介，且无法找到可靠的官方来源。
- 后台字段或保存方式发生明显变化。
- 保存操作可能覆盖另一个展品或讲解内容。

## 12. 完成标准

只有同时满足以下条件，才能报告上传完成：

- 后台展品名称集合与本地目标清单一致。
- 编号为唯一、连续的四位数字，并从 `0001` 开始。
- 每件展品都有缩略图和完整图片。
- 保存后重新打开，图片仍显示为服务器地址，而不是临时 `blob:` 地址。
- 每件展品都有对应的“展品介绍”。
- 每个博物馆都有计划中的“景点介绍”。
- 后台记录数与本地预期数一致，并且已经检查所有分页。
- 没有重复创建博物馆、展厅、展品或讲解内容。

## 13. 更新 Skill

更新 GitHub 仓库后，在安装目录中拉取最新版本：

```bash
git pull
```

Codex 通常会自动发现 Skill 的变化；如果更新后没有生效，重启 Codex。

## 14. 官方参考

- [OpenAI：Build skills](https://learn.chatgpt.com/docs/build-skills)
- [OpenAI：Save workflows as skills](https://learn.chatgpt.com/use-cases/reusable-codex-skills)

官方文档说明：Skill 是包含 `SKILL.md` 及可选脚本、参考资料和资源的目录；可以显式调用，也可以根据描述自动触发。仓库级和用户级本地目录、符号链接支持及重启后的重新发现方式，以上述官方文档为准。
