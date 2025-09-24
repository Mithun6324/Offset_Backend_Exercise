import hashlib, json
from sqlalchemy.exc import IntegrityError
from . import models, database

def canonical_string_for_id(payload: dict) -> bytes:
    norm = {
        'project_name': payload['project_name'].strip(),
        'registry': payload['registry'].strip(),
        'vintage': str(payload['vintage']).strip(),
        'quantity': int(payload['quantity'])
    }
    return json.dumps(norm, separators=(',', ':'), sort_keys=True).encode('utf-8')

def generate_deterministic_id(payload: dict) -> str:
    b = canonical_string_for_id(payload)
    return hashlib.sha256(b).hexdigest()

def create_record(payload):
    db = database.SessionLocal()
    try:
        data = payload.dict() if hasattr(payload, 'dict') else dict(payload)
        rec_id = generate_deterministic_id(data)
        rec = db.get(models.Record, rec_id)
        if rec:
            return ({
                'id': rec.id,
                'project_name': rec.project_name,
                'registry': rec.registry,
                'vintage': rec.vintage,
                'quantity': rec.quantity,
                'extra_metadata': rec.extra_metadata,
                'created_at': rec.created_at.isoformat() if rec.created_at else None
            }, False)
        new = models.Record(
            id=rec_id,
            project_name=data['project_name'],
            registry=data['registry'],
            vintage=str(data['vintage']),
            quantity=int(data['quantity']),
            extra_metadata=data
        )
        db.add(new)
        db.flush()
        ev = models.Event(record_id=rec_id, event_type='CREATED', payload=data)
        db.add(ev)
        db.commit()
        db.refresh(new)
        return ({
            'id': new.id,
            'project_name': new.project_name,
            'registry': new.registry,
            'vintage': new.vintage,
            'quantity': new.quantity,
            'extra_metadata': new.extra_metadata,
            'created_at': new.created_at.isoformat() if new.created_at else None
        }, True)
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def create_record_from_dict(d: dict):
    return create_record(d)

def retire_record(record_id: str):
    db = database.SessionLocal()
    try:
        rec = db.get(models.Record, record_id)
        if not rec:
            raise ValueError('Record not found')
        retire = models.RetireEvent(record_id=record_id, payload={'note': 'retired'})
        db.add(retire)
        ev = models.Event(record_id=record_id, event_type='RETIRED', payload={'note': 'retired'})
        db.add(ev)
        db.commit()
        db.refresh(ev)
        return {
            'id': ev.id,
            'record_id': ev.record_id,
            'event_type': ev.event_type,
            'payload': ev.payload,
            'created_at': ev.created_at.isoformat() if ev.created_at else None
        }
    except IntegrityError:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def get_record_with_events(record_id: str):
    db = database.SessionLocal()
    try:
        rec = db.get(models.Record, record_id)
        if not rec:
            return None
        events = db.query(models.Event).filter(models.Event.record_id==record_id).order_by(models.Event.created_at).all()
        ev_out = []
        for e in events:
            ev_out.append({
                'id': e.id,
                'record_id': e.record_id,
                'event_type': e.event_type,
                'payload': e.payload,
                'created_at': e.created_at.isoformat() if e.created_at else None
            })
        return {
            'id': rec.id,
            'project_name': rec.project_name,
            'registry': rec.registry,
            'vintage': rec.vintage,
            'quantity': rec.quantity,
            'extra_metadata': rec.extra_metadata,
            'created_at': rec.created_at.isoformat() if rec.created_at else None,
            'events': ev_out
        }
    finally:
        db.close()
