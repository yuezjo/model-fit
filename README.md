# Model Fit

**Status: Public Preview · v0.3.1-preview** · [Simplified Chinese](README.zh-CN.md)

Model Fit is a Codex skill that recommends a model and reasoning effort before you start a task. It compares the options available to you and explains when to keep your current settings. You make the switch in Codex.

Use it when a mistake would be hard to spot or expensive to fix. For a quick edit, you may use less of your allowance by going straight to the task.

## Install

[Download the skill](https://github.com/yuezjo/model-fit/releases/download/v0.3.1-preview/model-fit-v0.3.1-preview-skills.zip), unzip it and copy the entire `model-fit` folder into `~/.agents/skills/`. Reload Codex if needed.

**Upgrading?** Unzip the [full package](https://github.com/yuezjo/model-fit/releases/download/v0.3.1-preview/model-fit-v0.3.1-preview.zip). In the folder containing `install.py`, use Python 3.9+ to preview changes, then back up and update the existing skill.

```sh
python3 install.py
python3 install.py --apply
```

## Try it

Start with `$model-fit` and describe what you need. Attach the materials now or when you start. Mention a preference if you have one.

```text
$model-fit Compare sales and ad costs across two shops. Check refunds and rank the products to review first. If useful, compare possible reasons for the sales decline.
```

**Format example** · Actual options depend on your account and client.

| Priority | Model | Effort |
|---|---|---|
| **Balanced · Top pick** / Economy | **GPT-6.2 Sol** | **Medium** |
| Quality | GPT-6.3 Astra | High |

> **Keep Current** · GPT-6.2 Sol · Medium
>
> This setting can reconcile refunds and ad costs against both shops’ totals. Quality can weigh competing explanations for the decline, but savings are uncertain.
>
> Choose manually, then send **Start** separately for the whole task.

**Balanced** weighs improvements against extra usage. **Quality** stops when more effort would add little. **Economy** looks for the lowest expected usage that still meets the same requirements. Matching choices share a row.

After you choose your settings in Codex, send **Start** in the same conversation. Codex then checks refunds and ad costs and ranks the products to review.

For a staged task, **Start** covers the current stage. Choose **Do it all** at the outset or **Finish the rest** later to skip further switch prompts. Required approvals still apply.

## Preview

Automatic detection needs a compatible Codex client and Python 3.9+. Recommendations can vary. Asking for advice uses part of your allowance and can cost more than it saves.

[Installation help](docs/INSTALL.md) · [Validation](VALIDATION.md) · [Report an issue](https://github.com/yuezjo/model-fit/issues) · [MIT](LICENSE)

For feedback, include your version, client, expected result and what happened. Remove private details.
