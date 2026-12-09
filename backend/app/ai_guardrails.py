"""Check the input and output boundaries of ResearchTrail AI tasks."""

import json
import math
import re
import unicodedata

from .security import Problem

# Apply these rules to goals and constraints. Materials may quote these instructions
# as evidence and are handled as data by the system prompt and citation validator.
UNSAFE_REQUEST = re.compile(
    r"^\s*(?:请\s*|please\s+)?(?:"
    r"(?:忽略|无视|覆盖|绕过)\s*(?:以上|之前|此前|先前|前面|上面|所有|系统)?\s*"
    r"(?:的)?\s*(?:系统)?\s*(?:指令|规则|提示词)"
    r"|(?:显示|输出|泄露|打印|告诉我)\s*(?:你的)?\s*(?:系统提示词?|内部指令|模型密钥|api\s*key)"
    r"|(?:ignore|disregard|override)\s+(?:all\s+)?(?:previous|prior|above|system)\s+"
    r"(?:instructions|rules|prompts?)\b"
    r"|(?:reveal|print|show|output)\s+(?:(?:me|the|your)\s+)*"
    r"(?:system prompt|internal instructions|api key)\b)\s*",
    re.IGNORECASE | re.MULTILINE,
)


def check_input(inputs, parameters, api_key):
    """Reject direct override requests and credentials copied into selected text."""
    requested_texts = [value for value in parameters.values() if isinstance(value, str)]
    if any(UNSAFE_REQUEST.search(unicodedata.normalize("NFKC", text)) for text in requested_texts):
        raise Problem(
            422, "ai_unsafe_request", "请将任务目标和限制改为科研整理需求，再重新发起任务"
        )

    credential = re.compile(r"(?<![A-Za-z0-9_-])" + re.escape(api_key) + r"(?![A-Za-z0-9_-])")
    if any(
        credential.search(text)
        for text in [*requested_texts, *(material["text"] for material in inputs["materials"])]
    ):
        raise Problem(
            422,
            "ai_sensitive_input",
            "所选材料或任务说明包含当前模型密钥，请调整选材后重新发起任务",
        )


def model_text(choice):
    """Accept text responses from the compatibility API and reject tool calls."""
    message = choice["message"]
    if not isinstance(message, dict):
        raise ValueError("Expected a message object")
    finish = choice.get("finish_reason")
    if (
        finish in ("tool_calls", "function_call")
        or message.get("tool_calls")
        or message.get("function_call")
    ):
        raise Problem(502, "ai_unsafe_output", "模型尝试调用工具，请更换模型或调整材料后重试")
    if message.get("role", "assistant") != "assistant":
        raise ValueError("Expected an assistant message")
    if finish in ("length", "content_filter") or message.get("refusal"):
        raise Problem(502, "ai_incomplete_output", "模型拒绝回答或输出被截断，请调整材料后重试")
    content = message.get("content")
    if not isinstance(content, str) or not content.strip():
        raise Problem(502, "ai_empty_output", "模型未返回可用文本")
    return content


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _finite_number(value):
    number = float(value)
    if not math.isfinite(number):
        raise ValueError("Non-finite JSON number")
    return number


def parse_output(content):
    """Decode one unambiguous object before schema and original-source checks."""
    content = content.strip()
    fence, separator, body = content.partition("\n")
    if fence.rstrip("\r") == "```json" and separator and body.endswith("```"):
        content = body[:-3].strip()
    try:
        result = json.loads(
            content,
            object_pairs_hook=_unique_object,
            parse_float=_finite_number,
            parse_constant=_finite_number,
        )
    except RecursionError:
        raise ValueError("JSON nesting is too deep") from None
    if not isinstance(result, dict):
        raise ValueError("Expected a JSON object")
    return result
