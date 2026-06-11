from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AssignmentAssignees(Base):
    __tablename__ = "assignment_assignees"

    id = Column(Integer, primary_key=True, autoincrement=True)
    assignment_id = Column(Integer)
    user_id = Column(Integer)
    assigned_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Assignments(Base):
    __tablename__ = "assignments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    group_id = Column(Integer)
    title = Column(String)
    description = Column(String, nullable=True)
    due_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    status = Column(String, nullable=True)
    created_by = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Files(Base):
    __tablename__ = "files"

    id = Column(Integer, primary_key=True, autoincrement=True)
    group_id = Column(Integer)
    uploader_id = Column(Integer)
    file_name = Column(String)
    file_url = Column(String)
    file_type = Column(String, nullable=True)
    folder = Column(String, nullable=True)
    uploaded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Groups(Base):
    __tablename__ = "groups"

    id = Column(Integer, primary_key=True, autoincrement=True)
    owner_id = Column(Integer)
    name = Column(String)
    subject = Column(String, nullable=True)
    privacy = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Memberships(Base):
    __tablename__ = "memberships"

    id = Column(Integer, primary_key=True, autoincrement=True)
    group_id = Column(Integer)
    user_id = Column(Integer)
    role = Column(String, nullable=True)
    joined_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MessageReactions(Base):
    __tablename__ = "message_reactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    message_id = Column(Integer)
    user_id = Column(Integer)
    reaction = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Messages(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    group_id = Column(Integer)
    sender_id = Column(Integer)
    content = Column(String, nullable=True)
    attachment_url = Column(String, nullable=True)
    pinned = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Notifications(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    type = Column(String)
    payload = Column(String, nullable=True)
    is_read = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class ProgressEntries(Base):
    __tablename__ = "progress_entries"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    group_id = Column(Integer, nullable=True)
    study_hours = Column(Float, nullable=True)
    logged_date_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SessionRsvps(Base):
    __tablename__ = "session_rsvps"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    user_id = Column(Integer)
    response = Column(String, nullable=True)
    responded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Sessions(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    group_id = Column(Integer)
    creator_id = Column(Integer)
    title = Column(String)
    description = Column(String, nullable=True)
    scheduled_at_dt = Column(DateTime, server_default=text_sql("now()"))
    location_or_link = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    is_verified = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


