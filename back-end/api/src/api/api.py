from fastapi import FastAPI, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, UploadFile, Request, Response, HTTPException
from fastapi.responses import StreamingResponse
import hashlib
import secrets
import convert
import transcribe
import summarize
import db
import pdfconvert
from sqlite3 import Connection


app = FastAPI()

OWNER_COOKIE = "owner_token"
ONE_YEAR_SECONDS = 60 * 60 * 24 * 365

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def require_token(request: Request) -> str:
    token = request.cookies.get(OWNER_COOKIE)
    if not token:
        raise HTTPException(status_code=401, detail="Missing owner cookie")
    return token

    
def require_owner(token: str, conn: Connection) -> int:
    owner_id = db.get_owner_by_token(conn, hash_token(token))
    if owner_id is None:
        raise HTTPException(status_code=401, detail="Unknown owner")
    return owner_id
    

origins = [
    "http://localhost:5173"
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Return this browser's owner_id, creating a new owner (and cookie) if needed.
@app.get("/api/owner")
def get_or_create_owner(request: Request, response: Response):
    conn = db.get_conn()
    try:
        token = request.cookies.get(OWNER_COOKIE)
        owner_id = None

        if token:
            owner_id = db.get_owner_by_token(conn, hash_token(token))

        if owner_id is None:
            # TODO: Handle token collision
            token = secrets.token_urlsafe(32)
            owner_id = db.create_owner(conn, hash_token(token))
            conn.commit()
    finally:
        conn.close()

    assert token is not None
    response.set_cookie(
        key=OWNER_COOKIE,
        value=token,
        max_age=ONE_YEAR_SECONDS,
        httponly=True,
        samesite="lax",
    )
    return {"owner_id": owner_id}


# Run the full pipeline (convert -> transcribe -> summarize) on one upload,
# saving the meeting, transcript and summary under this browser's owner.
@app.post("/api/pipeline")
def run_pipeline(request: Request, file: UploadFile):
    token = require_token(request)

    conn = db.get_conn()
    try:
        owner_id = require_owner(token, conn)
        meeting_id = db.create_meeting(conn, owner_id)
        db.update_meeting_status(conn, meeting_id, "processing")
        conn.commit()

        try:
            audio = convert.run(file.file)
            text = transcribe.run(audio)
            title, summary = summarize.run(text)
        except ValueError as e:
            db.update_meeting_status(conn, meeting_id, "failed")
            conn.commit()
            raise HTTPException(status_code=400, detail=str(e))
        except Exception:
            db.update_meeting_status(conn, meeting_id, "failed")
            conn.commit()
            raise

        # TODO: Change architecture so model names are not hard coded
        db.save_transcript(conn, meeting_id, text, whisper_model="large-v3-turbo")
        db.save_summary(conn, meeting_id, title, summary, llm_model="llama3.2:3b")
        db.update_meeting_status(conn, meeting_id, "complete")
        conn.commit()
    finally:
        conn.close()

    return {"meeting_id": meeting_id, "summary": summary, "transcript": text, "title": title}


@app.get("/api/meetings")
def get_meetings(request: Request):
    token = require_token(request)
    conn = db.get_conn()
    try:
        owner_id = require_owner(token, conn)
        meetings = db.get_meetings(conn, owner_id)
    finally:
        conn.close()
    return [{"id": id, "title": title} for title, id in meetings]


@app.get("/api/transcript/{meeting_id}")
def get_transcript(request: Request, meeting_id: int):
    token = require_token(request)
    conn = db.get_conn()
    try:
        owner_id = require_owner(token, conn)
        if not db.owns_meeting(conn, owner_id, meeting_id):
            raise HTTPException(status_code=404, detail="Meeting not found")
        transcript = db.get_transcript(conn, meeting_id)
    finally:
        conn.close()
    if transcript is None:
        raise HTTPException(status_code=404, detail="Transcript not found")
    return {"transcript": transcript[0]}


@app.get("/api/summary/{meeting_id}")
def get_summary(request: Request, meeting_id: int):
    token = require_token(request)
    conn = db.get_conn()
    try:
        owner_id = require_owner(token, conn)
        if not db.owns_meeting(conn, owner_id, meeting_id):
            raise HTTPException(status_code=404, detail="Meeting not found")
        summary = db.get_summary(conn, meeting_id)
    finally:
        conn.close()
    if summary is None:
        raise HTTPException(status_code=404, detail="Summary not found")
    return {"summary": summary[0]}

@app.get("/api/pdf/{meeting_id}")
def get_pdf(request: Request, meeting_id: int):
    token = require_token(request)
    conn = db.get_conn()
    try:
        owner_id = require_owner(token, conn)
        if not db.owns_meeting(conn, owner_id, meeting_id):
            raise HTTPException(status_code=404, detail="Meeting not found")
        summary = db.get_summary(conn, meeting_id)
        title = db.get_title(conn, meeting_id)
    finally:
        conn.close()
    if summary is None:
        raise HTTPException(status_code=404, detail="Summary not found")
    filename = title[0] or f"meeting-{meeting_id}"
    pdf = pdfconvert.run(summary[0])
    if pdf:
        pdf.seek(0)
        return StreamingResponse(
            pdf,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}.pdf"'},
        )
    else:
        raise HTTPException(status_code=500, detail="Pdf conversion failed")
