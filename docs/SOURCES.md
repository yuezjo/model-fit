# Implementation references

Reviewed 12 December 2026.

- [Build skills](https://learn.chatgpt.com/docs/build-skills) describes the skill directory and the explicit invocation policy in `agents/openai.yaml`.
- [App Server](https://learn.chatgpt.com/docs/app-server#list-models-modellist) documents provider-specific picker data, model-specific efforts, pagination and hidden entries. [Reading a stored thread](https://learn.chatgpt.com/docs/app-server#read-a-stored-thread-without-resuming) does not resume work. Metadata fields may be absent.
- [Model controls](https://learn.chatgpt.com/docs/models) and [task examples](https://developers.openai.com/api/docs/guides/model-selection) inform the dated selection guide. Capability estimates cannot prove current access.
- [Usage and pricing](https://learn.chatgpt.com/docs/pricing) distinguishes allowance and credit pricing. Model Fit has no universal price ranking.
- [Custom UI](https://developers.openai.com/plugins/build/chatgpt-ui) depends on host and app capabilities. The portable interaction here is the conversation itself.

The three priorities, stop conditions and private profile format are Model Fit design choices.
