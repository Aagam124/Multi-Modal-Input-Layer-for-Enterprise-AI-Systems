from . import config
from .hf_client import call_chat_completion, InferenceError
from .schema import is_success


AGENT_MODEL = "zai-org/GLM-4.5V:novita"


def respond(schema_instance: dict) -> str:

    if not is_success(schema_instance):
        metadata = schema_instance.get("metadata", {})
        error = metadata.get("error", "unknown error")
        input_type = schema_instance.get("input_type", "unknown")

        return f"Sorry, I couldn't process that {input_type} input: {error}"

    content = schema_instance.get("content", "") or ""

    if not isinstance(content, str):
        content = str(content)

    content = content.strip()

    if not content:
        input_type = schema_instance.get("input_type", "unknown")
        return (
            f"I received a {input_type} input "
            "but it produced no usable content."
        )

    if not config.HF_API_TOKEN:
        return (
            '[demo mode — no HF_API_TOKEN set] '
            f'Received: "{content[:200]}"'
        )

    input_type = schema_instance.get("input_type", "unknown")

    prompt = (
        "You are the final response agent in a multimodal input pipeline.\n\n"
        "Give ONLY the final answer to the user.\n"
        "Do not provide reasoning.\n"
        "Do not provide analysis.\n"
        "Do not describe your reasoning process.\n"
        "Do not use <think> tags.\n"
        "Keep the answer concise and useful.\n\n"
        f"Input modality: {input_type}\n\n"
        f"User content:\n{content}\n\n"
        "/nothink"
    )

    try:
        response = call_chat_completion(
            AGENT_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=1024,
        )

        result = response.json()

        if not isinstance(result, dict):
            return "[agent returned an invalid response]"

        choices = result.get("choices") or []

        if not choices:
            return "[agent returned no choices]"

        message = choices[0].get("message") or {}

        if not isinstance(message, dict):
            return "[agent returned an invalid message]"

        agent_content = message.get("content")

        if isinstance(agent_content, str):
            agent_content = agent_content.strip()

            if agent_content:
                return agent_content

        reasoning = message.get("reasoning_content")

        if isinstance(reasoning, str) and reasoning.strip():

            reasoning = reasoning.strip()

            if "</think>" in reasoning:
                answer = reasoning.split("</think>", 1)[1].strip()

                if answer:
                    return answer

        return "[agent returned no final answer]"

    except InferenceError as exc:
        return f"[agent call failed: {exc}]"

    except Exception as exc:
        return f"[agent response processing failed: {exc}]"