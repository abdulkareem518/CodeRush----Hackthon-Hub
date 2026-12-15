from sqlalchemy.orm import Session

from app.models.form_record import FormRecord
from app.schemas.form_record import FormRecordCreate
from app.services.encryption import encrypt_data, decrypt_data


def create_form_record(
    db: Session,
    user_id: int,
    form_data: FormRecordCreate
):
    new_record = FormRecord(
        user_id=user_id,
        name=form_data.name,
        email=form_data.email,
        sensitive_data=encrypt_data(form_data.sensitive_data)
    )

    try:
        db.add(new_record)
        db.commit()
        db.refresh(new_record)

        return {
            "id": new_record.id,
            "user_id": new_record.user_id,
            "name": new_record.name,
            "email": new_record.email,
            "sensitive_data": decrypt_data(new_record.sensitive_data),
            "created_at": new_record.created_at
        }

    except Exception:
        db.rollback()
        raise


def get_user_form_records(db: Session, user_id: int):
    records = db.query(FormRecord).filter(
        FormRecord.user_id == user_id
    ).order_by(FormRecord.id.desc()).all()

    return [
        {
            "id": record.id,
            "user_id": record.user_id,
            "name": record.name,
            "email": getattr(record, "email", "") or "",
            "sensitive_data": decrypt_data(record.sensitive_data),
            "created_at": record.created_at
        }
        for record in records
    ]
