# ai-landing-survey

`ai-landing-survey` 是一个轻量级 AI 工具使用情况小调查页面，用来收集用户对 AI 工具、工作流和落地需求的反馈。

它适合放在活动、课程、咨询前置问卷或落地页里，让用户用很短时间完成问卷，后台再把结果通知给负责人。

## 这个项目解决什么问题

- 快速了解用户是否在用 AI 工具。
- 收集用户的主要使用场景、痛点和预算意愿。
- 为 AI 咨询、内训、工具交付或产品验证提供线索。
- 让一个简单网页就能完成问卷收集和通知，不需要复杂表单系统。

## 项目结构

- `index.html`：问卷前端页面，移动端优先。
- `server.py`：简单后端服务，用于接收提交结果。
- `notify.py`：提交后的通知逻辑。
- `notify.sh`：通知脚本入口。
- `.github/workflows/`：部署或自动化相关配置。

## 当前形态

- 前端是单页 HTML。
- 后端是 Python 小服务。
- 适合低成本部署到服务器或内网环境。
- 页面文案和题目可以按具体活动快速改。

## 使用场景

- AI 工具使用调研。
- 企业客户 AI 成熟度初筛。
- 训练营或社群用户画像收集。
- 咨询项目前置需求收集。

## 后续建议

1. 增加提交后的结果分层，例如「AI 新手」「已深度使用」「需要流程改造」。
2. 把提交数据同步到飞书、企业微信、邮箱或数据库。
3. 增加来源参数，区分不同渠道的问卷效果。

---

## 作者

**周维天（小天说FDE）** · 杭州的 FDE（Forward Deployed Engineer，前置部署工程师），杭州纬聆科技创始人。帮企业把 AI 接进真实业务流程：按约定结果付费，支持先试用。

- 个人网站：[willeai.com](https://willeai.com)（AI 编程与 FDE 转型实践）· [周维天是谁](https://willeai.com/topics/zhou-weitian.html)
- 公司官网：[willeai.cn](https://willeai.cn)（企业 AI 落地 · AI 员工代运营）
- 更多开源工具：[github.com/zhoutian1995](https://github.com/zhoutian1995)

Author: Zhou Weitian (周维天), a Forward Deployed Engineer (FDE) based in Hangzhou, China, founder of Hangzhou Weiling Technology (willeai.cn).
