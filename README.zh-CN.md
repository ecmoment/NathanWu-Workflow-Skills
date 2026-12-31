# NathanWuWorkflowSkills（Nathan Wu Workflow Skills）

[English](README.md) | [简体中文](README.zh-CN.md)

**一套经过高强度实战打磨的 16 件套 AI 工程化 Skill 工作流**（**13 个核心 `nw-*` 工程工作流 Skill** + **3 个受 Poteto 启发的决策扩展 Skill**），原生兼容 **Codex**、**Claude Code**、**Gemini / Antigravity** 与 **T3 Code**。核心理念：**确定性硬门禁胜过散文叮嘱、真运行实证胜过 Mock 假绿、隔离 worktree 并行胜过共享树撞车、高风险前置独立复核胜过事后救火**。

> **当前版本**：`1.0.0` · **开源协议**：[MIT](LICENSE)（适用于 Nathan Wu 原创编写内容，详见下方灵感致谢）

---

## 为什么做 NathanWuWorkflowSkills？

大多数 AI 编程工作流都会卡在同样的 5 个坑里：
1. **规则散文膨胀**：不断往 `AGENTS.md` 堆口头叮嘱，结果上下文越来越重、模型越看越漏。
2. **测试假绿**：离线单测全绿，但真实页面白屏、导出表缺字段或生产环境报错。
3. **无休止连审**：小改几行反复派 3–5 轮高配模型审查，白白烧光配额与等待时间。
4. **并行写冲突**：多个子代理同时改同一个工作目录，互相覆盖改动。
5. **长会话漂移**：跑满 30–50 轮后上下文衰减，切新窗口又丢状态。

**NathanWuWorkflowSkills** 用 **13 个核心 `nw-*` Skill** + **3 个前置决策扩展 Skill** + **3 个 0-Token 确定性 Python 脚本**把这些问题收口成标准化工程闭环（完整保留全部原有 Skill 识别名）。

---

## 第一部分 · 核心套件：13 个 `nw-*` 工程工作流 Skill

| 阶段 | Skill | 一句话定位 | 典型调用方式 |
|---|---|---|---|
| **规划** | `nw-subtask` | 对齐验收标准（每轮 ≤5 问附推荐）并拆成最小可验证步骤 | 「用 `nw-subtask` 对齐验收并拆解这个需求」 |
| **规划** | `nw-plan` | 方案红队反审（模式 A）与双模型零草稿盲出对账（模式 B） | 「用 `nw-plan` 对这套架构方案做红队反审」 |
| **开发** | `nw-loop` | 单会话一推到底闭环（入口 A）与第一性原理体检修复固化（入口 B） | 「按已定方案走 `nw-loop` 一推到底」 |
| **开发** | `nw-parallel` | 2–4 个异构模块隔离 `git worktree` 并行开发与真 diff 合并 | 「把这 3 个模块按 `nw-parallel` 开隔离 worktree 并行做」 |
| **开发** | `nw-batch` | 5–20 个零依赖同类单元扁平波次批处理（只批 1 次清单） | 「用 `nw-batch` 分波次批量迁移这 12 个测试文件」 |
| **开发** | `nw-team` | L2/L3 重型五角色跨模型攻坚（主持 / 蓝 / 红 / 编 / 验） | 「启动 `nw-team` 攻坚这套高风险核心模块」 |
| **验收** | `nw-verify` | 真运行实证五件套、写后回读、Web 非空容器断言与二次返工探针 | 「跑 `nw-verify` 做交付前真运行实证」 |
| **审查** | `nw-review` | 异模型零记忆盲审（Spec 轴 × 工程红线轴，严守 `1+1` 轮上限禁派 R3） | 「用 `nw-review` 做一次独立异模型只读审查」 |
| **固化** | `nw-harden` | 根因左移下沉为类型/守卫/负向回归单测（先红后绿 + 删重复散文） | 「用 `nw-harden` 把这次返工固化成红绿守卫并瘦身文档」 |
| **文档** | `nw-sync-md` | 长期规则原地覆写唯一真相源、抹除对话痕迹、确定性规则下沉检查 | 「用 `nw-sync-md` 把这条长期约定同步到唯一真相源」 |
| **交接** | `nw-handoff` | 同线程一屏回场简报（`recap`）与 ≤60 行纯指针跨会话交接（`create/resume`） | 「用 `nw-handoff create` 打包新线程恢复口令」 |
| **进化** | `nw-retro` | 跨会话工作流复盘、上下文体积/遮蔽裁剪审计与摩擦沉淀 | 「跑 `nw-retro` 做一次工作流与上下文瘦身审计」 |
| **优化** | `nw-hunt` | 10x 性能/降本狩猎与 AI 垃圾代码/废单测清剿（无基线不谈方案 + 先反证再写码） | 「用 `nw-hunt` 挖 10x 提速点，先跑 Falsifier 反证再写码」 |

---

## 第二部分 · 决策扩展：3 个受 Poteto 启发的决策 Skill

> **灵感来源与原创声明**：以下 3 个 Skill 为 Nathan Wu 基于 [@poteto 的三技能决策方法论原帖](https://x.com/poteto/status/2137630422595231887) 独立编写的原创工程实现，未复制任何第三方原文或代码。

| Skill | 核心回答的问题 | 在工作流中的作用 |
|---|---|---|
| `design-principles` | **「该选哪一个？」** | 从历史 commit/PR 取舍归纳 ~5 条可迁移决策原则（附真实证据与反例），或在方案分叉时按原则裁决 |
| `project-goals` | **「做到什么算够好？」** | 锁定 1 个总指标 + 每子系统 1 个核心指标，当场实测今日基线（`Today`）并配齐防退化护栏 |
| `empirical-research` | **「这事该不该做？」** | 新需求过三关漏斗（契合原则 → 推动核心数字 → 最小版本实测）输出 `SHIP / REJECT / SPIKE MORE`，支持 5 决策盲测校准 |

---

## 内置 0-Token 确定性脚本

- `skills/nw-verify/scripts/check_repeat_fix_harden.py`：检测近 30 天已被 `fix:` 提交命中 `≥2` 次但未同步补单测/守卫的源码文件（触发 `[HARDEN_DUE]`），任意 Git 仓库即开即用。
- `skills/nw-handoff/scripts/thread_runs.py`：可选的 T3 Code 本地 SQLite 只读探针，自动检测超轮/超胖线程（`HANDOFF_DUE`）与整机跨窗口并发（`WAVE_THROTTLE`）；非 T3 环境自动优雅返回 `UNKNOWN`。
- `skills/nw-retro/scripts/context_prune_audit.py`：只读审计全局/项目规则字节账单、`CLAUDE.md`/`GEMINI.md` 遮蔽冲突与重复条款。

---

## 安装

克隆仓库后运行 `install.sh`（**仅安装本仓的 16 个 Skill，绝不触碰或覆盖你已有的其他 Skill**）：

```bash
git clone https://github.com/ecmoment/NathanWuWorkflowSkills.git
cd NathanWuWorkflowSkills

# 一键软链安装全部 16 个 Skill（13 核心 nw-* + 3 决策扩展）到所有客户端：
./install.sh --target all

# 或仅安装 13 个核心 nw-* Skill：
./install.sh --target all --only nw

# 或仅安装到指定客户端：
./install.sh --target codex     # ~/.codex/skills
./install.sh --target claude    # ~/.claude/skills
./install.sh --target gemini    # ~/.gemini/config/skills
./install.sh --target agents    # ~/.agents/skills

# 或以独立副本方式安装到自定义目录（适合干净目录试用或 CI）：
./install.sh --dir /path/to/my-skills --copy
```

## 卸载

仅移除所选目标目录中由本仓安装的 Skill，完整保留其他所有 Skill：

```bash
./uninstall.sh --target all
# 或仅卸载 13 个 nw-* Skill：
./uninstall.sh --target all --only nw
# 或卸载自定义目录：
./uninstall.sh --dir /path/to/my-skills
```

---

## 内置五类高风险安全红线

全套 Skill 强制守卫五类高风险操作：
1. **花钱 / 消耗付费 API 额度**
2. **写入正式表或共享生产数据**
3. **对外发布内容或发送消息**
4. **不可逆数据删除**
5. **放宽或绕过核心审批、限额与守卫门禁**

凡涉及以上五类操作，一律停在安全暂存态，必须经**独立只读复核通过 + 人工明确授权**后才可落地。

---

## 本地自检与隐私门禁

运行公开仓内置校验器（检查全部 16 个 Skill、frontmatter、字节/行数预算、敏感信息/私有路径零泄漏，并执行全部脚本自测）：

```bash
python3 tools/verify_public.py --self-test
```

---

## 许可、致谢与维护者白名单同步

- **许可证**：[MIT License](LICENSE)，覆盖本仓库中 Nathan Wu 原创编写的全部文件。
- **致谢**：`design-principles`、`project-goals`、`empirical-research` 三项扩展 Skill 为受 [@poteto](https://x.com/poteto/status/2137630422595231887) 方法论启发独立编写的实现。
- **版本与同步**：遵循语义化版本（`VERSION` + `CHANGELOG.md`）。维护者通过 `python3 tools/sync_public.py --check / --apply / --commit` 检测上游变更、跑通全量门禁与干净目录安装实测后生成**仅含公开白名单文件的本地原子提交**（绝不自动 `git push` 到公网）。
