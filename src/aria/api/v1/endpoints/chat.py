"""Chat endpoint — thin router that delegates to extracted modules.

Modules:
- state.py: Session state machine, thread management, diagnostic tracking
- drive_lookup.py: Motor TAG → drive mapping table
- image_search.py: Image index search for inline technical drawings
"""

import json
import logging
import time
from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel

from aria.api.dependencies import RAGPipelineDep, SettingsDep
from aria.api.v1.schemas.chat import ChatCompletionRequest, ChatMessage

# Extracted modules
from .state import (
    process_user_input,
    process_assistant_output,
    format_conversation_state,
    get_thread,
    append_to_thread,
    build_full_messages,
)
from .image_search import search_images_for_query, build_image_block  # noqa: F401  (ready when re-enabled)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/models")
async def list_models(settings: SettingsDep, pipeline: RAGPipelineDep):
    """Returns available models list (OpenAI API compatible).
    
    Shows the currently active model (may differ from settings if hot-swapped).
    """
    active_model = pipeline.current_model
    return {
        "object": "list",
        "data": [
            {
                "id": active_model,
                "object": "model",
                "created": int(time.time()),
                "owned_by": "aria-backend",
                "active": True,
            }
        ],
    }


class ModelSwitchRequest(BaseModel):
    """Request to switch the active LLM model at runtime."""
    model: str  # e.g. "qwen3:30b-cloud", "qwen3-vl:235b-cloud"


@router.get("/active-model")
async def get_active_model(pipeline: RAGPipelineDep):
    """Returns the currently active LLM model."""
    return {
        "model": pipeline.current_model,
        "status": "active",
    }


@router.post("/active-model")
async def switch_model(request: ModelSwitchRequest, pipeline: RAGPipelineDep):
    """Hot-swap the LLM model without restarting the server.
    
    The change is immediate and affects all subsequent requests.
    Previous chat sessions are preserved.
    """
    old_model = pipeline.switch_model(request.model)
    return {
        "previous_model": old_model,
        "current_model": pipeline.current_model,
        "status": "switched" if old_model != request.model else "unchanged",
    }


@router.post("/chat/completions")
async def chat_completions(
    request: ChatCompletionRequest,
    settings: SettingsDep,
    pipeline: RAGPipelineDep,
):
    """
    Main chat endpoint with server-side thread memory.
    Maintains full conversation history per session_id.
    """
    model_used = pipeline.current_model
    session_id = request.session_id or "default"
    
    # Build full message list from server-side thread + incoming
    full_messages = build_full_messages(session_id, request.messages)
    user_msg = full_messages[-1].content
    
    # Process user input BEFORE generating response (updates state immediately)
    process_user_input(session_id, user_msg)
    
    # Get conversation state for this session (now reflects user's input)
    conversation_state = format_conversation_state(session_id)
    
    logger.info(f"[Thread {session_id}] Messages in thread: {len(full_messages)}, "
                f"last user msg: {user_msg[:80]}...")

    # CASE 1: STREAMING
    if request.stream:
        async def stream_and_store():
            """Stream response and store assistant reply in thread."""
            assistant_response = ""
            async for chunk_str in pipeline.astream_openai_format(full_messages, model_used, session_id=session_id, conversation_state=conversation_state):
                # Intercept [DONE] - we'll send it ourselves after images
                if "[DONE]" in chunk_str:
                    continue
                yield chunk_str
                # Capture the response content
                try:
                    json_str = chunk_str.replace("data: ", "").strip()
                    if json_str:
                        data = json.loads(json_str)
                        content_chunk = data["choices"][0]["delta"].get("content", "")
                        if content_chunk:
                            assistant_response += content_chunk
                except (json.JSONDecodeError, KeyError):
                    pass
            
            # Image search disabled for now
            # user_query = full_messages[-1].content
            # relevant_images = search_images_for_query(user_query)
            relevant_images = []
            
            # Handle empty response (e.g., model thinking consumed all tokens)
            if not assistant_response.strip():
                fallback = "Mi scusi, si è verificato un problema nella generazione della risposta. Può ripetere l'ultima informazione?"
                fallback_chunk = json.dumps({
                    "id": f"chatcmpl-{int(time.time())}",
                    "object": "chat.completion.chunk",
                    "choices": [{"delta": {"content": fallback}, "index": 0}]
                })
                yield f"data: {fallback_chunk}\n\n"
                assistant_response = fallback

            # Store assistant response in thread and sync step from output
            if assistant_response:
                append_to_thread(session_id, "assistant", assistant_response)
                process_assistant_output(session_id, assistant_response)
            
            yield "data: [DONE]\n\n"
        
        return StreamingResponse(
            stream_and_store(), media_type="text/event-stream"
        )

    # CASE 2: NO-STREAMING
    full_response = ""

    async for chunk_str in pipeline.astream_openai_format(full_messages, model_used, session_id=session_id, conversation_state=conversation_state):
        if "[DONE]" in chunk_str:
            break

        try:
            json_str = chunk_str.replace("data: ", "").strip()
            if not json_str:
                continue

            data = json.loads(json_str)
            content_chunk = data["choices"][0]["delta"].get("content", "")
            if content_chunk:
                full_response += content_chunk

        except json.JSONDecodeError:
            continue
        except Exception as exc:
            logger.error(f"Error parsing chunk: {exc}")
            continue

    # Handle empty response
    if not full_response.strip():
        full_response = "Mi scusi, si è verificato un problema nella generazione della risposta. Può ripetere l'ultima informazione?"

    # Store assistant response in server-side thread and sync step from output
    append_to_thread(session_id, "assistant", full_response)
    process_assistant_output(session_id, full_response)
    
    # Image search disabled for now
    # user_query = full_messages[-1].content
    # relevant_images = search_images_for_query(user_query)
    relevant_images = []
    
    logger.info(f"[Thread {session_id}] Total messages now: {len(get_thread(session_id))}, "
                f"images found: {len(relevant_images)}")

    return JSONResponse(
        content={
            "id": f"chatcmpl-{int(time.time())}",
            "object": "chat.completion",
            "created": int(time.time()),
            "model": model_used,
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": full_response},
                    "finish_reason": "stop",
                }
            ],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            "session_id": session_id,
        }
    )


# ===================== EXPORT CHAT CONVERSATION =====================

class ChatExportRequest(BaseModel):
    session_id: str
    messages: list
    model: str = ""
    rating: int = 0
    notes: str = ""


@router.post("/chat/export")
async def export_chat(request: ChatExportRequest):
    """Export a chat conversation as a Markdown file in test_results/."""
    from datetime import datetime

    project_root = Path(__file__).resolve().parent.parent.parent.parent.parent.parent
    results_dir = project_root / "test_results"
    results_dir.mkdir(exist_ok=True)

    now = datetime.now()
    timestamp = now.strftime("%Y%m%d_%H%M%S")
    filename = f"manual_test_{timestamp}.md"
    filepath = results_dir / filename

    # Build markdown content
    lines = []
    lines.append(f"# AriA — Test Manuale")
    lines.append(f"")
    lines.append(f"- **Data:** {now.strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"- **Session ID:** {request.session_id}")
    lines.append(f"- **Modello:** {request.model}")
    lines.append(f"- **Messaggi totali:** {len(request.messages)}")
    if request.rating > 0:
        stars = '\u2b50' * request.rating
        lines.append(f"- **Valutazione:** {stars} ({request.rating}/5)")
    if request.notes:
        lines.append(f"- **Note:** {request.notes}")
    lines.append(f"")
    lines.append(f"---")
    lines.append(f"")

    turn = 0
    for msg in request.messages:
        role = msg.get("role", "unknown")
        content = msg.get("content", "")

        if role == "user":
            turn += 1
            lines.append(f"## Turno {turn}")
            lines.append(f"")
            lines.append(f"**Operatore:**")
            lines.append(f"")
            lines.append(f"> {content}")
            lines.append(f"")
        elif role == "assistant":
            msg_rating = msg.get("rating", 0)
            lines.append(f"**AriA:**")
            lines.append(f"")
            lines.append(content)
            lines.append(f"")
            if msg_rating and msg_rating > 0:
                rating_stars = '\u2b50' * msg_rating
                lines.append(f"> {rating_stars} **Valutazione risposta: {msg_rating}/5**")
                lines.append(f"")
            lines.append(f"---")
            lines.append(f"")

    md_content = "\n".join(lines)
    filepath.write_text(md_content, encoding="utf-8")

    logger.info(f"Chat exported to {filepath} ({len(request.messages)} messages)")

    return JSONResponse(content={
        "status": "ok",
        "filename": filename,
        "path": str(filepath),
        "messages_count": len(request.messages),
    })


# /chat/stateful endpoint REMOVED
# Unified architecture: all chat goes through /chat/completions
# which uses _session_state + machine state + anti-repetition.
# See ARCHITECTURAL PROBLEMS AND SOLUTIONS doc for rationale.
