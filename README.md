# 问学 WenXue · 中文数学陪练

**孩子卡住，只提示一步。方法和结果都对了，就停下来。** 想再试一道，由孩子自己决定。

给小学中高年级家庭和老师的 AI 陪练 Skill。当前为 **1.0.0-rc.4 公开测试版**，非商业使用免费。请由家长或老师操作，先看一眼提示，再决定怎么说给孩子听。

[下载安装包 ZIP](https://raw.githubusercontent.com/wenxueaigege/wenxue-math-coach/main/packages/wenxue-math-coach-1.0.0-rc.4.zip) · [安装说明](#安装到-codex) · [反馈一次体验](https://github.com/wenxueaigege/wenxue-math-coach/issues/new?template=feedback.yml) · [使用许可](LICENSE.md)

## 先看一句提示

> **孩子**　0.35 × 5，我先算 35 × 5，得了 175。然后呢？
>
> **问学**　175 先留着。看一眼原来的 0.35，小数点右边有几位？

这是为演示编写的例子。孩子说出正确的做法和结果后，问学会简短确认，结束这道题。只说对了结果，最多再问一次做法。孩子说想停，就停。

## 家长用手机先试一题

复制下面这段话到你常用的 AI 助手。这个简版只演示对话方式，完整的教学规则、计算核对和同类题需要安装下面的 Skill。

```text
请用中文陪我做一道小学数学题。接着我已经算出的部分，
只提示下一小步，等我回答。别提前给答案。
如果只有结果正确，最多问一次做法。做法和结果都对了就停。
我说不想做了就停。只有我主动要新题时才出一道。

我算 0.35×5，先算了 35×5=175，接下来卡住了。
```

**可以观察两件事。** 提示后，孩子能不能自己写出下一步？孩子自愿再练时，换一道新题，能不能在没有提示的情况下说清做法？一道题做对了，还不能说明已经长期掌握。

## 安装到 Codex

1. 下载上方的 ZIP。也可从[文件页](packages/wenxue-math-coach-1.0.0-rc.4.zip)选择 **Download raw file**。解压后保留整个 `wenxue-math-coach` 文件夹。
2. 在一个单独的练习项目里，将这个文件夹放进 `.agents/skills/`。确认入口是 `.agents/skills/wenxue-math-coach/SKILL.md`。已有同名目录时请先核对版本，避免覆盖。
3. 用 Codex 打开该项目，新开会话，输入下面的示例。若没有识别到技能，检查目录层级并重启 Codex。参见 [Codex 技能说明](https://developers.openai.com/codex/skills/)。

```text
$wenxue-math-coach 陪我做 1/2+1/3。我把分子和分母分别相加，得到了 2/5。
```

观察助手有没有先提醒你想一想每一份的大小。接着可以试说“先不做了”，看看它会不会就此停下。

## 包里有什么

- [教学规则](skills/wenxue-math-coach/SKILL.md)和[分题型示例](skills/wenxue-math-coach/references/teaching.md)帮助助手判断何时提醒、核对和收尾。
- [核对程序](skills/wenxue-math-coach/scripts/verify.py)辅助检查小数乘整数、异分母真分数相加、求一个量的百分之几、长方形面积。只支持部分题面和表达，详见[使用范围](skills/wenxue-math-coach/references/tools.md)。
- [同类练习](skills/wenxue-math-coach/scripts/practice.py)每类 10 道。孩子主动要求时，一次只给一道题面。
- 两个可选程序使用 Python 3.9 或更高版本的标准库。程序本身不联网。没有运行条件时，助手仍可用教学文字陪练，结果需人工核对。下载文件可用 [SHA-256 校验值](packages/SHA256SUMS)核验。

## 费用、隐私和反馈

**模型由你选择的 AI 助手提供。** 安装包不含模型、账号或密钥。助手可能收费、保存对话和工具调用，也可能算错。请遵守所用平台的年龄与使用要求。只输入必要的数学内容，请勿上传有身份信息的作业、照片或聊天记录。

技能不会自动向项目作者发送使用情况，不建立跨会话学习档案。欢迎家长和老师[用选项反馈一次体验](https://github.com/wenxueaigege/wenxue-math-coach/issues/new?template=feedback.yml)。需要登录 GitHub，账号名和反馈内容公开可见。请保留默认标题，不要写孩子的个人信息、原话或贴截图。

欢迎分享本仓库链接。家庭学习、无偿辅导和非商业教学可免费试用。转售、付费集成及授权范围外的再分发需另获书面许可。详见[本版许可](LICENSE.md)。
