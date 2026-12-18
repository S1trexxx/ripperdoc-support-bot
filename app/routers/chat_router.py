from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import User, ChatSession, Message
from app.schemas import SessionResponse, MessageCreate, ChatTurnResponse, HistoryResponse
from app.auth import get_current_user
from app.bot_logic import generate_bot_reply

router = APIRouter(prefix="/chat", tags=["Диалог с ботом"])

async def _verify_session_owner(session_id: int, user_id: int, db: AsyncSession) -> ChatSession:
    result = await db.execute(select(ChatSession).where(ChatSession.id == session_id))
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Диагностическая сессия #{session_id} не найдена"
        )
    if session.user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Доступ запрещен: сессия принадлежит другому пользователю"
        )
    return session

@router.post("/session", response_model=SessionResponse, status_code=status.HTTP_201_CREATED)
async def create_session(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> ChatSession:
    new_session = ChatSession(user_id=current_user.id)
    db.add(new_session)
    await db.commit()
    await db.refresh(new_session)
    return new_session

@router.post("/message", response_model=ChatTurnResponse)
async def send_message(
    payload: MessageCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> ChatTurnResponse:
    await _verify_session_owner(payload.session_id, current_user.id, db)

    user_msg = Message(session_id=payload.session_id, sender="user", text=payload.text)
    bot_reply_text = generate_bot_reply(payload.text)
    bot_msg = Message(session_id=payload.session_id, sender="bot", text=bot_reply_text)

    db.add_all([user_msg, bot_msg])
    await db.commit()
    await db.refresh(user_msg)
    await db.refresh(bot_msg)

    return ChatTurnResponse(user_message=user_msg, bot_message=bot_msg)

@router.get("/history/{session_id}", response_model=HistoryResponse)
async def get_history(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
) -> HistoryResponse:
    if session_id <= 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Некорректный ID сессии")

    await _verify_session_owner(session_id, current_user.id, db)

    result = await db.execute(
        select(Message).where(Message.session_id == session_id).order_by(Message.id.asc())
    )
    messages = result.scalars().all()
    return HistoryResponse(session_id=session_id, messages=list(messages))
