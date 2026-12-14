# Model Fit

**公开预览版 · v0.3.1-preview** · [English](README.md)

Model Fit 是一个 Codex 技能。它在任务开始前比较你实际可用的模型和推理档位，给出推荐，并说明什么时候可以保持当前设置。需要换档时，由你在 Codex 里手动选择。

当错误难以发现或返工代价高时，值得先问一下。简单的小改动直接做，可能更省额度。

## 安装

[下载轻量包](https://github.com/yuezjo/model-fit/releases/download/v0.3.1-preview/model-fit-v0.3.1-preview-skills.zip)，解压后把整个 `model-fit` 文件夹复制到 `~/.agents/skills/`。如果没有显示，重新打开 Codex。

**从旧版升级？** 解压[完整包](https://github.com/yuezjo/model-fit/releases/download/v0.3.1-preview/model-fit-v0.3.1-preview.zip)，在包含 `install.py` 的目录中用 Python 3.9 或更高版本依次运行以下命令。第一行预览变更，第二行备份旧版并更新。

```sh
python3 install.py
python3 install.py --apply
```

## 试试看

输入 `$model-fit`，说明想做什么。可以直接附上材料，也可以开始时再发。有偏好就一起说。

```text
$model-fit 比较两家店的销售额和广告费，核对退款，列出最值得优先检查的商品。有需要的话，再比较销售额下滑的几种可能原因。
```

**格式示例** · 实际可选项取决于账号和客户端。

| 方案 | 模型 | 推理档位 |
|---|---|---|
| **均衡 · 推荐** / 节省优先 | **GPT-6.2 Sol** | **Medium** |
| 质量优先 | GPT-6.3 Astra | High |

> **保持当前** · GPT-6.2 Sol · Medium
>
> 当前档位足以按两家店的总账核对退款和广告费。质量优先可进一步分析业绩下滑的几种可能原因，能否省额度尚不确定。
>
> 请手动选档，再单独回复 **「开始」** 执行整个任务。

**均衡**权衡质量和用量。**质量优先**只在能明显改善结果时继续升档。**节省优先**在满足同样要求的前提下，尽量减少总用量。相同配置合并显示。

在 Codex 里保留当前设置或手动换档，然后在同一对话里单独回复 **「开始」**。Codex 随后就会核对退款和广告费，列出优先检查的商品。

分阶段时，**「开始」** 只授权当前阶段。可以在一开始回复 **「直接做完」**，或在中途回复 **「剩下直接做完」** 来跳过换档提醒。必要的审批仍然保留。

## 预览说明

自动识别需要兼容的 Codex 客户端和 Python 3.9 或更高版本。推荐结果可能有差异。选档本身会消耗额度，有时会超过执行阶段省下的用量。

[安装帮助](docs/INSTALL.md) · [验证记录](VALIDATION.md) · [反馈问题](https://github.com/yuezjo/model-fit/issues) · [MIT 许可证](LICENSE)

反馈时请注明版本、客户端、预期和实际结果，并移除私人信息。
