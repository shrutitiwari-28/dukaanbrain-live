"""AI routes. /interpret and /scan-bill only return drafts; /confirm is the only write path."""
from fastapi import APIRouter, File, HTTPException, UploadFile
from app.schemas.ai import AskRequest, InterpretRequest
from app.schemas.transaction import TransactionInput
from app.services import gemini_service as gem
from app.services.analytics import qa_context
from app.services.ledger import ConfirmError, confirm
from app.services.store import get_store
from app.services.validator import validate

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/interpret")
def interpret(body: InterpretRequest):
    if not body.transcript.strip():
        raise HTTPException(400, "Empty instruction")
    store = get_store()
    try:
        inp = gem.extract_transaction(body.transcript, body.language, store.list_items(), store.list_customers())
    except Exception as exc:
        raise HTTPException(502, f"Gemini could not read that: {exc}")
    draft = validate(inp, store)
    if inp.intent == "question":
        draft["intent"] = "question"
    return draft


@router.post("/scan-bill")
async def scan_bill(file: UploadFile = File(...)):
    store = get_store()
    try:
        inp = gem.scan_bill(await file.read(), file.content_type or "image/jpeg", store.list_items())
    except RuntimeError as exc:
        raise HTTPException(503, str(exc))
    except Exception as exc:
        raise HTTPException(502, f"Could not read the bill: {exc}")
    return dict(draft=validate(inp, store))


@router.post("/confirm")
def confirm_transaction(body: TransactionInput):
    try:
        return dict(transaction=confirm(body, get_store()))
    except ConfirmError as exc:
        raise HTTPException(422, detail=exc.errors)


@router.post("/ask")
def ask(body: AskRequest):
    try:
        return dict(answer=gem.answer_question(body.question, qa_context(get_store())))
    except Exception as exc:
        raise HTTPException(502, f"Gemini could not answer: {exc}")
