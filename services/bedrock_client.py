import json
import boto3

from services.config import (
    AWS_ACCESS_KEY_ID,
    AWS_SECRET_ACCESS_KEY,
    AWS_DEFAULT_REGION,
    BEDROCK_MODEL_ID,
)


def invoke_bedrock(agent_name: str, prompt_text: str) -> str:
    """
    Real Bedrock invocation for the MVP.
    Uses Anthropic Claude-style messages API via Bedrock runtime.
    """

    if not AWS_ACCESS_KEY_ID or not AWS_SECRET_ACCESS_KEY:
        return "[BEDROCK ERROR]\nAWS credentials are missing in .env"

    if not AWS_DEFAULT_REGION:
        return "[BEDROCK ERROR]\nAWS_DEFAULT_REGION is missing in .env"

    if not BEDROCK_MODEL_ID:
        return "[BEDROCK ERROR]\nBEDROCK_MODEL_ID is missing in .env"

    try:
        client = boto3.client(
            "bedrock-runtime",
            region_name=AWS_DEFAULT_REGION,
            aws_access_key_id=AWS_ACCESS_KEY_ID,
            aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
        )

        system_prompt = (
            "You are an enterprise FP&A AI agent. "
            "Your job is to support reporting, variance analysis, KPI interpretation, "
            "and management commentary. "
            "Be precise, structured, business-oriented, and concise. "
            "Do not invent facts outside the provided context. "
            "If context is insufficient, say what is missing."
        )

        user_message = f"""
Agent Type: {agent_name}

Task Context:
{prompt_text}

Instructions:
- Produce a finance-focused answer
- Use clear business language
- Highlight important drivers, risks, and implications
- Keep the answer management-friendly
""".strip()

        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 1200,
            "temperature": 0.2,
            "system": system_prompt,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": user_message
                        }
                    ]
                }
            ]
        }

        response = client.invoke_model(
            modelId=BEDROCK_MODEL_ID,
            body=json.dumps(body),
            contentType="application/json",
            accept="application/json"
        )

        response_body = json.loads(response["body"].read())

        content_blocks = response_body.get("content", [])
        output_text_parts = []

        for block in content_blocks:
            if block.get("type") == "text":
                output_text_parts.append(block.get("text", ""))

        final_text = "\n".join(output_text_parts).strip()

        if not final_text:
            return "[BEDROCK ERROR]\nModel returned an empty response."

        return final_text

    except Exception as e:
        return f"[BEDROCK ERROR]\n{str(e)}"