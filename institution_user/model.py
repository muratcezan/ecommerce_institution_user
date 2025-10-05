# models/users/institution_model.py

import uuid
from datetime import datetime
from slugify import slugify
from shared_db import db

class Institution(db.Model):
    __tablename__ = "institutions"

    # UUID primary key
    id         = db.Column(
                   db.String(36),
                   primary_key=True,
                   default=lambda: str(uuid.uuid4())
                 )

    name       = db.Column(db.String(255), nullable=False)
    identification_num   = db.Column(db.String(50), nullable=True)
    slug       = db.Column(db.String(255), nullable=False, unique=True)

    official_title       = db.Column(db.String(255), nullable=True)
    mission              = db.Column(db.Text, nullable=True)
    logo_image           = db.Column(db.String(255), nullable=True)
    banner_image         = db.Column(db.String(255), nullable=True)
    founding_year        = db.Column(db.Integer, nullable=True)
    activity_area        = db.Column(db.String(255), nullable=True)
    beneficiaries        = db.Column(db.String(255), nullable=True)
    head                 = db.Column(db.String(255), nullable=True)
    contact_person_name  = db.Column(db.String(255), nullable=True)
    contact_person_title = db.Column(db.String(255), nullable=True)
    contact_phone        = db.Column(db.String(50), nullable=True)
    contact_email        = db.Column(db.String(100), nullable=True)
    address              = db.Column(db.Text, nullable=True)
    office_phone         = db.Column(db.String(50), nullable=True)
    office_email         = db.Column(db.String(100), nullable=True)
    website              = db.Column(db.String(255), nullable=True)
    store_url            = db.Column(db.String(255), nullable=True)

    is_verified = db.Column(db.Boolean, nullable=False, default=False)
    is_active   = db.Column(db.Boolean, nullable=False, default=True)

    created_at = db.Column(
                   db.DateTime,
                   nullable=False,
                   default=datetime.utcnow
                 )
    updated_at = db.Column(
                   db.DateTime,
                   nullable=False,
                   default=datetime.utcnow,
                   onupdate=datetime.utcnow
                 )

    def __repr__(self):
        return f"<Institution {self.name!r}>"
