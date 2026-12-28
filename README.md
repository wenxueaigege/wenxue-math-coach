# 问学 WenXue · 中文数学陪练 Skill

**1.0.0-rc.3　·　私有评审版**

孩子卡住时只给一步提示，核对结果和方法后就停。孩子想再练时，才给一道同类新题。当前聚焦小数乘整数、异分母加法、求一个量的百分之几和长方形面积。

[下载独立安装包](packages/wenxue-math-coach-1.0.0-rc.3.zip) · [查看技能目录](skills/wenxue-math-coach) · [许可草案](skills/wenxue-math-coach/LICENSE.md)

## 在 Codex 项目中使用

1. 下载上面的 ZIP 并解压，保留整个 `wenxue-math-coach` 文件夹。已有同名技能时先检查版本。
2. 将文件夹放入练习项目的 `.agents/skills/` 中。确认入口路径为 `.agents/skills/wenxue-math-coach/SKILL.md`。
3. 在该项目的新会话中输入下面的合成示例。

```text
$wenxue-math-coach 陪我算 0.35×5。我先算到了 175，给我一个提示。
```

模型由使用的 AI 助手提供。可选的核对和换题脚本只用 Python 3.9 及以上版本的标准库。脚本不可用时仍可按教学文字陪练。软件本身不提供模型账号或密钥。对话的费用和保留设置由所用助手决定，请勿输入儿童身份信息或真实聊天记录。

## 校验安装包

在 `packages` 目录运行 `shasum -a 256 -c SHA256SUMS`。本候选版的 SHA-256 为

```text
0a1f07fbedb20463898d1c12ce41c3e5a61f107a2304169abcb6e2eb5d666cb4
```

该仓库仅用于私有评审，尚未对外发布或授予公众许可。
