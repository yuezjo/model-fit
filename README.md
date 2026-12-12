# Model Fit

**Status: Public Preview · v0.3.0-preview** · [Simplified Chinese](README.zh-CN.md)

Model Fit is a Codex skill that helps you choose a model and reasoning effort for your task. It tells you when your current settings are enough and what you could gain by switching.

## Install

[Download the skill](https://github.com/yuezjo/model-fit/releases/download/v0.3.0-preview/model-fit-v0.3.0-preview-skills.zip), unzip it, and copy the entire `model-fit` folder to `~/.agents/skills/`. Reload Codex if needed.

**Upgrading?** Unzip the [full package](https://github.com/yuezjo/model-fit/releases/download/v0.3.0-preview/model-fit-v0.3.0-preview.zip) and run these commands from the folder containing `install.py` with Python 3.9+. The first previews the changes. The second backs up older entries and installs the update.

```sh
python3 install.py
python3 install.py --apply
```

## Try it

```text
$model-fit Review my shop's sales and suggest what to improve first.
```

**Example** · Options vary by account and client.

| Priority | Model | Reasoning |
|---|---|---|
| Quality | GPT-6.3 Astra | High |
| **Balanced · Recommended · Current** | **GPT-6.2 Sol** | **Extra High** |
| Economy | GPT-6.2 Sol | Medium |

> Keep your current settings to check sales and ad costs. Choose Quality if you want to dig deeper into competing explanations for a drop in orders.

Keep your settings or change them in Codex, then reply **Start** in a separate message. Codex will begin the review. You control the switch.

For longer tasks, Model Fit can suggest a change when the next step calls for it. Reply **Finish the rest** to skip further model prompts. Any required approvals still apply.

## Preview

Automatic detection needs a compatible Codex environment and Python 3.9+. Recommendations are estimates. Actual usage and savings vary.

[Installation help](docs/INSTALL.md) · [Validation](VALIDATION.md) · [Report an issue](https://github.com/yuezjo/model-fit/issues) · [MIT](LICENSE)

For feedback, include your version, client, expected result and what happened. Remove private details.
