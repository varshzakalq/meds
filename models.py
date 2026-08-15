from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import or_
from datetime import datetime

db = SQLAlchemy()


# data class -- same pattern as your `mytask` model
class Notification(db.Model):
    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    body = db.Column(db.String(255))
    link = db.Column(db.String(255))
    created = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"Notification {self.id}"


class Medicine(db.Model):
    __tablename__ = "medicines"

    id = db.Column(db.Integer, primary_key=True)             # our own auto PK, not the CSV's Sr No
    drug_code = db.Column(db.String(50), unique=True)          # "Drug Code"
    generic_name = db.Column(db.String(200), nullable=False)   # "Generic Name"
    unit_size = db.Column(db.String(50))                       # "Unit Size"
    mrp = db.Column(db.Float)                                   # "MRP"
    group_name = db.Column(db.String(120))                      # "Group Name"

    def to_dict(self):
        return {
            "id": self.id,
            "drug_code": self.drug_code,
            "generic_name": self.generic_name,
            "unit_size": self.unit_size,
            "mrp": self.mrp,
            "group_name": self.group_name,
        }

    @classmethod
    def search(cls, query, limit=5):
        """
        Search by generic name / drug code / group, ranked by best match first, capped at `limit`.
        SQLAlchemy parameterizes ilike() args automatically -> safe from SQL injection.
        """
        query = (query or "").strip()
        if not query:
            return []

        like_term = f"%{query}%"
        starts_term = f"{query}%"

        # CASE-based ranking: prefix matches on generic_name come first
        rank = db.case((cls.generic_name.ilike(starts_term), 0), else_=1)

        results = (
            cls.query
            .filter(or_(
                cls.generic_name.ilike(like_term),
                cls.drug_code.ilike(like_term),
                cls.group_name.ilike(like_term),
            ))
            .order_by(rank, cls.generic_name.asc())
            .limit(limit)
            .all()
        )
        return [r.to_dict() for r in results]
