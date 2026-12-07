### Core modules ###


### Type hint modules ###


### Internal modules ###
from ..base import SystemPromptBase
from ...services import PROMPT_FILES


class GPT(SystemPromptBase):
    def __init__(self, **kwargs):
        """
        For GPT API.
        """
        super().__init__(**kwargs)


    def _load_service_prompt(self,service: str) -> str:
        """
        Load additional system prompt content for a service persona.

        The persona-to-file mapping lives in
        `prompts/system_prompts/services/__init__.py`.

        If the persona has no file, return an empty string.
        """
        if not service or not isinstance(service, str):
            return ""

        prompt_path = PROMPT_FILES.get(service)

        if prompt_path is None or not prompt_path.is_file():
            return ""

        return prompt_path.read_text(encoding="utf-8")


    def __call__(
        self,
        user_prompt: str,
        context: str = "",
        service: str = "",
        history_messages: list[dict[str, str]] | None = None
    ) -> list[dict[str, str]]:
        """
        Apply system prompt with user prompt and context.

        Args:
            user_prompt (str): question with the retrieved context embedded.
            context (str, optional): context retrieved. Defaults to "".
            service (str, optional): service name for loading specific system prompt. Defaults to "".
            history_messages (list[dict[str, str]] | None, optional): prior user and
                assistant turns, placed between the system message and the current
                question so the LLM sees a real conversation thread. Defaults to None.

        Returns:
            messages (list[dict[str, str]]): messages for the Ollama/OpenAI chat API.
        """
        # Compose the system content: base self.prefix + (optional) file content
        prompt_service = self._load_service_prompt(service)
        composed_prefix = self.prefix + (prompt_service if prompt_service else "")

        messages: list[dict[str, str]] = [
            {
                "role": "system",
                "content": composed_prefix
            }
        ]

        # Only user and assistant turns are forwarded: the composed prefix above
        # already carries the system persona.
        for turn in history_messages or []:
            if turn.get("role") in ("user", "assistant"):
                messages.append({
                    "role": turn["role"],
                    "content": turn["content"]
                })

        # Current user turn with RAG context embedded by user_prompter.
        messages.append({
            "role": "user",
            "content": user_prompt
        })

        return messages