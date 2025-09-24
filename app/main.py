from fastapi import FastAPI, HTTPException, Depends
from . import crud, schemas, database
from sqlalchemy.exc import IntegrityError
from fastapi.responses import JSONResponse

app = FastAPI(title="Offset - Carbon Credit Ledger")
database.init_db()

@app.post("/records", response_model=schemas.RecordOut)
def create_record(payload: schemas.RecordCreate):
    try:
        rec, created = crud.create_record(payload)
    except IntegrityError as e:
        raise HTTPException(status_code=400, detail=str(e))
    status = 201 if created else 200
    return JSONResponse(status_code=status, content=rec)

@app.post("/records/{record_id}/retire", response_model=schemas.EventOut, status_code=201)
def retire_record(record_id: str):
    try:
        event = crud.retire_record(record_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except IntegrityError as e:
        raise HTTPException(status_code=409, detail="Already retired")
    return event

@app.get("/records/{record_id}", response_model=schemas.RecordWithEvents)
def get_record(record_id: str):
    rec = crud.get_record_with_events(record_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Record not found")
    return rec

@app.post("/import-sample")
def import_sample():
    # helper endpoint to import sample-registry.json shipped with project
    from pathlib import Path
    import json
    p = Path(__file__).parent.parent / 'sample-registry.json'
    if not p.exists():
        raise HTTPException(status_code=404, detail="sample-registry.json not found")
    data = json.loads(p.read_text(encoding='utf-8'))
    created = []
    for item in data:
        try:
            rec, was_created = crud.create_record_from_dict(item)
            created.append({'id': rec['id'], 'created': was_created})
        except Exception as e:
            created.append({'error': str(e), 'item': item})
    return {"imported": created}
