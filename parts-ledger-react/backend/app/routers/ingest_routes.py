import os
import uuid

from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session

from ..auth import get_current_user
from ..config import settings
from ..database import get_db
from ..grouping import exact_key, group_key
from ..ingest.pdf_extractor import extract_invoice
from ..models import IngestJob, Invoice, LineItem
from ..schemas import IngestConfirmIn, IngestJobOut

router = APIRouter(
    prefix="/api/ingest", tags=["ingest"], dependencies=[Depends(get_current_user)]
)


def _job_out(job: IngestJob) -> IngestJobOut:
    return IngestJobOut(
        id=job.id,
        filename=job.filename,
        status=job.status,
        error=job.error,
        header=job.header,
        rows=job.rows,
        created_at=job.created_at.isoformat(),
    )


@router.post("/upload", response_model=IngestJobOut)
async def upload_pdf(file: UploadFile, db: Session = Depends(get_db)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Upload a PDF file")
    os.makedirs(settings.upload_dir, exist_ok=True)
    stored = os.path.join(settings.upload_dir, f"{uuid.uuid4().hex}_{file.filename}")
    with open(stored, "wb") as f:
        f.write(await file.read())

    job = IngestJob(filename=file.filename, stored_path=stored, status="uploaded")
    db.add(job)
    db.commit()
    db.refresh(job)

    try:
        result = extract_invoice(stored, file.filename)
        job.header = result.header
        job.rows = result.rows
        job.status = "parsed"
        if result.warnings:
            job.error = "; ".join(result.warnings)
    except Exception as exc:  # noqa: BLE001 - surface parser failures to the reviewer
        job.status = "failed"
        job.error = str(exc)
    db.commit()
    db.refresh(job)
    return _job_out(job)


@router.get("/jobs", response_model=list[IngestJobOut])
def list_jobs(db: Session = Depends(get_db)):
    jobs = db.query(IngestJob).order_by(IngestJob.created_at.desc()).limit(50).all()
    return [_job_out(j) for j in jobs]


@router.post("/jobs/{job_id}/confirm", response_model=IngestJobOut)
def confirm_job(job_id: int, payload: IngestConfirmIn, db: Session = Depends(get_db)):
    job = db.get(IngestJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    if job.status == "confirmed":
        raise HTTPException(status_code=400, detail="Job already confirmed")
    if not payload.rows:
        raise HTTPException(status_code=400, detail="No rows to import")

    invoice = Invoice(
        source_file=payload.source_file or job.filename,
        supplier=payload.supplier,
        invoice_no=payload.invoice_no,
        invoice_date=payload.invoice_date,
        vehicle=payload.vehicle,
        chassis=payload.chassis,
    )
    db.add(invoice)
    db.flush()
    for row in payload.rows:
        db.add(
            LineItem(
                invoice_id=invoice.id,
                description=row.description,
                part_no=row.part_no,
                price=row.price,
                group_key=group_key(row.description),
                exact_key=exact_key(row.description),
            )
        )
    job.status = "confirmed"
    db.commit()
    db.refresh(job)
    return _job_out(job)


@router.delete("/jobs/{job_id}")
def discard_job(job_id: int, db: Session = Depends(get_db)):
    job = db.get(IngestJob, job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    db.delete(job)
    db.commit()
    return {"ok": True}
