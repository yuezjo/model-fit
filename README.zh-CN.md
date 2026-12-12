# Model Fit

**公开预览 · v0.3.0-preview** · [English](README.md)

Model Fit 帮你在 Codex 里选模型和推理档位。说出任务，就能知道当前配置够不够用，换档有什么好处。

## 安装

[下载轻量包](https://github.com/yuezjo/model-fit/releases/download/v0.3.0-preview/model-fit-v0.3.0-preview-skills.zip)，解压后把整个 `model-fit` 文件夹复制到 `~/.agents/skills/`。如未显示，重新打开 Codex。

**从旧版升级？** 解压[完整包](https://github.com/yuezjo/model-fit/releases/download/v0.3.0-preview/model-fit-v0.3.0-preview.zip)，在 `install.py` 所在目录用 Python 3.9 或更高版本运行以下命令。第一行预览变更，第二行备份旧入口并安装新版。

```sh
python3 install.py
python3 install.py --apply
```

## 试试看

```text
$model-fit 帮我分析店铺的销售情况，看看最值得先改进什么。
```

**推荐示例** · 实际可选项取决于账号和客户端。

| 方案 | 模型 | 推理档位 |
|---|---|---|
| 质量优先 | GPT-6.3 Astra | High |
| **均衡 · 推荐 · 当前** | **GPT-6.2 Sol** | **Extra High** |
| 节省优先 | GPT-6.2 Sol | Medium |

> 当前配置足够核对销售额和广告费。如果想深入判断订单减少的几种可能原因，可以选质量优先。

在 Codex 里保留当前设置或手动换档，再单独回复 **「开始」**，Codex 就会着手分析。

长任务中，如果下一步值得换档，Model Fit 会提醒你。回复 **「剩下直接做完」** 可以跳过后续换档提醒，必要的审批仍然保留。

## 预览说明

自动识别需要兼容的 Codex 环境和 Python 3.9 或更高版本。选档建议仅供参考，实际额度消耗和节省效果因任务而异。

[安装帮助](docs/INSTALL.md) · [验证记录](VALIDATION.md) · [反馈问题](https://github.com/yuezjo/model-fit/issues) · [MIT 许可证](LICENSE)

反馈时请注明版本、客户端、预期和实际结果，并移除私人信息。
