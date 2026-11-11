from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from ai_lld_lab.core.errors import AppError
from ai_lld_lab.llm.chat_interface import ChatInterface
from ai_lld_lab.web.dependencies import get_chat_client

app = FastAPI(title="ai-lld-lab")


@app.exception_handler(AppError)
def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.code, "message": exc.message},
    )


class ChatRequest(BaseModel):
    message: str
    system_prompt: str | None = None


class ChatResponse(BaseModel):
    reply: str


@app.post("/chat", response_model=ChatResponse)
def chat(
    body: ChatRequest,
    chat_client: ChatInterface = Depends(get_chat_client),
) -> ChatResponse:
    reply = chat_client.invoke(body.message, body.system_prompt)
    return ChatResponse(reply=reply)
