from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.Notifications)

    notifications_all = query.all()
    notifications_all = (
        [new_data.to_dict() for new_data in notifications_all]
        if notifications_all
        else notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_all": notifications_all},
    }
    return res


async def get_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    notifications_one = query.first()

    notifications_one = (
        (
            notifications_one.to_dict()
            if hasattr(notifications_one, "to_dict")
            else vars(notifications_one)
        )
        if notifications_one
        else notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_one": notifications_one},
    }
    return res


async def post_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    type: str = raw_data.type
    payload: str = raw_data.payload
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "type": type,
        "is_read": is_read,
        "payload": payload,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_notifications = models.Notifications(**record_to_be_added)
    db.add(new_notifications)
    db.commit()
    db.refresh(new_notifications)
    notifications_inserted_record = new_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_inserted_record": notifications_inserted_record},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_assignment_assignees(
    request: Request,
    db: Session,
):

    query = db.query(models.AssignmentAssignees)

    assignment_assignees_all = query.all()
    assignment_assignees_all = (
        [new_data.to_dict() for new_data in assignment_assignees_all]
        if assignment_assignees_all
        else assignment_assignees_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assignment_assignees_all": assignment_assignees_all},
    }
    return res


async def get_assignment_assignees_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssignmentAssignees)
    query = query.filter(and_(models.AssignmentAssignees.id == id))

    assignment_assignees_one = query.first()

    assignment_assignees_one = (
        (
            assignment_assignees_one.to_dict()
            if hasattr(assignment_assignees_one, "to_dict")
            else vars(assignment_assignees_one)
        )
        if assignment_assignees_one
        else assignment_assignees_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assignment_assignees_one": assignment_assignees_one},
    }
    return res


async def get_groups(
    request: Request,
    db: Session,
):

    query = db.query(models.Groups)

    groups_all = query.all()
    groups_all = (
        [new_data.to_dict() for new_data in groups_all] if groups_all else groups_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"groups_all": groups_all},
    }
    return res


async def get_groups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Groups)
    query = query.filter(and_(models.Groups.id == id))

    groups_one = query.first()

    groups_one = (
        (groups_one.to_dict() if hasattr(groups_one, "to_dict") else vars(groups_one))
        if groups_one
        else groups_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"groups_one": groups_one},
    }
    return res


async def get_assignments(
    request: Request,
    db: Session,
):

    query = db.query(models.Assignments)

    assignments_all = query.all()
    assignments_all = (
        [new_data.to_dict() for new_data in assignments_all]
        if assignments_all
        else assignments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assignments_all": assignments_all},
    }
    return res


async def get_session_rsvps(
    request: Request,
    db: Session,
):

    query = db.query(models.SessionRsvps)

    session_rsvps_all = query.all()
    session_rsvps_all = (
        [new_data.to_dict() for new_data in session_rsvps_all]
        if session_rsvps_all
        else session_rsvps_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_rsvps_all": session_rsvps_all},
    }
    return res


async def get_session_rsvps_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionRsvps)
    query = query.filter(and_(models.SessionRsvps.id == id))

    session_rsvps_one = query.first()

    session_rsvps_one = (
        (
            session_rsvps_one.to_dict()
            if hasattr(session_rsvps_one, "to_dict")
            else vars(session_rsvps_one)
        )
        if session_rsvps_one
        else session_rsvps_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_rsvps_one": session_rsvps_one},
    }
    return res


async def post_session_rsvps(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessionRsvps,
):
    session_id: Union[int, float] = raw_data.session_id
    user_id: Union[int, float] = raw_data.user_id
    response: str = raw_data.response
    responded_at_dt: str = convert_to_datetime(raw_data.responded_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "response": response,
        "session_id": session_id,
        "responded_at_dt": responded_at_dt,
    }
    new_session_rsvps = models.SessionRsvps(**record_to_be_added)
    db.add(new_session_rsvps)
    db.commit()
    db.refresh(new_session_rsvps)
    session_rsvps_inserted_record = new_session_rsvps.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_rsvps_inserted_record": session_rsvps_inserted_record},
    }
    return res


async def get_memberships(
    request: Request,
    db: Session,
):

    query = db.query(models.Memberships)

    memberships_all = query.all()
    memberships_all = (
        [new_data.to_dict() for new_data in memberships_all]
        if memberships_all
        else memberships_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_all": memberships_all},
    }
    return res


async def get_memberships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Memberships)
    query = query.filter(and_(models.Memberships.id == id))

    memberships_one = query.first()

    memberships_one = (
        (
            memberships_one.to_dict()
            if hasattr(memberships_one, "to_dict")
            else vars(memberships_one)
        )
        if memberships_one
        else memberships_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_one": memberships_one},
    }
    return res


async def post_memberships(
    request: Request,
    db: Session,
    raw_data: schemas.PostMemberships,
):
    group_id: Union[int, float] = raw_data.group_id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "group_id": group_id,
        "joined_at_dt": joined_at_dt,
    }
    new_memberships = models.Memberships(**record_to_be_added)
    db.add(new_memberships)
    db.commit()
    db.refresh(new_memberships)
    memberships_inserted_record = new_memberships.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_inserted_record": memberships_inserted_record},
    }
    return res


async def get_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.Sessions)

    sessions_all = query.all()
    sessions_all = (
        [new_data.to_dict() for new_data in sessions_all]
        if sessions_all
        else sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_all": sessions_all},
    }
    return res


async def get_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    sessions_one = query.first()

    sessions_one = (
        (
            sessions_one.to_dict()
            if hasattr(sessions_one, "to_dict")
            else vars(sessions_one)
        )
        if sessions_one
        else sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_one": sessions_one},
    }
    return res


async def post_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessions,
):
    group_id: Union[int, float] = raw_data.group_id
    creator_id: Union[int, float] = raw_data.creator_id
    title: str = raw_data.title
    description: str = raw_data.description
    scheduled_at_dt: str = convert_to_datetime(raw_data.scheduled_at_dt)
    location_or_link: str = raw_data.location_or_link
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "group_id": group_id,
        "creator_id": creator_id,
        "description": description,
        "created_at_dt": created_at_dt,
        "scheduled_at_dt": scheduled_at_dt,
        "location_or_link": location_or_link,
    }
    new_sessions = models.Sessions(**record_to_be_added)
    db.add(new_sessions)
    db.commit()
    db.refresh(new_sessions)
    sessions_inserted_record = new_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_inserted_record": sessions_inserted_record},
    }
    return res


async def get_files(
    request: Request,
    db: Session,
):

    query = db.query(models.Files)

    files_all = query.all()
    files_all = (
        [new_data.to_dict() for new_data in files_all] if files_all else files_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"files_all": files_all},
    }
    return res


async def put_session_rsvps_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionRsvpsId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    user_id: Union[int, float] = raw_data.user_id
    response: str = raw_data.response
    responded_at_dt: str = convert_to_datetime(raw_data.responded_at_dt)

    query = db.query(models.SessionRsvps)
    query = query.filter(and_(models.SessionRsvps.id == id))
    session_rsvps_edited_record = query.first()

    if session_rsvps_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "response": response,
            "session_id": session_id,
            "responded_at_dt": responded_at_dt,
        }.items():
            setattr(session_rsvps_edited_record, key, value)

        db.commit()

        db.refresh(session_rsvps_edited_record)

        session_rsvps_edited_record = (
            session_rsvps_edited_record.to_dict()
            if hasattr(session_rsvps_edited_record, "to_dict")
            else vars(session_rsvps_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_rsvps_edited_record": session_rsvps_edited_record},
    }
    return res


async def delete_session_rsvps_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionRsvps)
    query = query.filter(and_(models.SessionRsvps.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        session_rsvps_deleted = record_to_delete.to_dict()
    else:
        session_rsvps_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_rsvps_deleted": session_rsvps_deleted},
    }
    return res


async def get_progress_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.ProgressEntries)

    progress_entries_all = query.all()
    progress_entries_all = (
        [new_data.to_dict() for new_data in progress_entries_all]
        if progress_entries_all
        else progress_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_entries_all": progress_entries_all},
    }
    return res


async def get_progress_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProgressEntries)
    query = query.filter(and_(models.ProgressEntries.id == id))

    progress_entries_one = query.first()

    progress_entries_one = (
        (
            progress_entries_one.to_dict()
            if hasattr(progress_entries_one, "to_dict")
            else vars(progress_entries_one)
        )
        if progress_entries_one
        else progress_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_entries_one": progress_entries_one},
    }
    return res


async def post_progress_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostProgressEntries,
):
    user_id: Union[int, float] = raw_data.user_id
    group_id: Union[int, float] = raw_data.group_id
    study_hours: float = raw_data.study_hours
    logged_date_dt: str = convert_to_datetime(raw_data.logged_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "group_id": group_id,
        "study_hours": study_hours,
        "created_at_dt": created_at_dt,
        "logged_date_dt": logged_date_dt,
    }
    new_progress_entries = models.ProgressEntries(**record_to_be_added)
    db.add(new_progress_entries)
    db.commit()
    db.refresh(new_progress_entries)
    progress_entries_inserted_record = new_progress_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_entries_inserted_record": progress_entries_inserted_record},
    }
    return res


async def put_progress_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProgressEntriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    group_id: Union[int, float] = raw_data.group_id
    study_hours: float = raw_data.study_hours
    logged_date_dt: str = convert_to_datetime(raw_data.logged_date_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProgressEntries)
    query = query.filter(and_(models.ProgressEntries.id == id))
    progress_entries_edited_record = query.first()

    if progress_entries_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "group_id": group_id,
            "study_hours": study_hours,
            "created_at_dt": created_at_dt,
            "logged_date_dt": logged_date_dt,
        }.items():
            setattr(progress_entries_edited_record, key, value)

        db.commit()

        db.refresh(progress_entries_edited_record)

        progress_entries_edited_record = (
            progress_entries_edited_record.to_dict()
            if hasattr(progress_entries_edited_record, "to_dict")
            else vars(progress_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_entries_edited_record": progress_entries_edited_record},
    }
    return res


async def delete_progress_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProgressEntries)
    query = query.filter(and_(models.ProgressEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        progress_entries_deleted = record_to_delete.to_dict()
    else:
        progress_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"progress_entries_deleted": progress_entries_deleted},
    }
    return res


async def get_messages(
    request: Request,
    db: Session,
):

    query = db.query(models.Messages)

    messages_all = query.all()
    messages_all = (
        [new_data.to_dict() for new_data in messages_all]
        if messages_all
        else messages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_all": messages_all},
    }
    return res


async def get_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    messages_one = query.first()

    messages_one = (
        (
            messages_one.to_dict()
            if hasattr(messages_one, "to_dict")
            else vars(messages_one)
        )
        if messages_one
        else messages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_one": messages_one},
    }
    return res


async def post_messages(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessages,
):
    group_id: Union[int, float] = raw_data.group_id
    sender_id: Union[int, float] = raw_data.sender_id
    content: str = raw_data.content
    attachment_url: str = raw_data.attachment_url
    pinned: Union[int, float] = raw_data.pinned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "pinned": pinned,
        "content": content,
        "group_id": group_id,
        "sender_id": sender_id,
        "created_at_dt": created_at_dt,
        "attachment_url": attachment_url,
    }
    new_messages = models.Messages(**record_to_be_added)
    db.add(new_messages)
    db.commit()
    db.refresh(new_messages)
    messages_inserted_record = new_messages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_inserted_record": messages_inserted_record},
    }
    return res


async def post_groups(
    request: Request,
    db: Session,
    raw_data: schemas.PostGroups,
):
    owner_id: Union[int, float] = raw_data.owner_id
    name: str = raw_data.name
    subject: str = raw_data.subject
    privacy: str = raw_data.privacy
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "privacy": privacy,
        "subject": subject,
        "owner_id": owner_id,
        "created_at_dt": created_at_dt,
    }
    new_groups = models.Groups(**record_to_be_added)
    db.add(new_groups)
    db.commit()
    db.refresh(new_groups)
    groups_inserted_record = new_groups.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"groups_inserted_record": groups_inserted_record},
    }
    return res


async def put_groups_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGroupsId,
):
    id: str = raw_data.id
    owner_id: Union[int, float] = raw_data.owner_id
    name: str = raw_data.name
    subject: str = raw_data.subject
    privacy: str = raw_data.privacy
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Groups)
    query = query.filter(and_(models.Groups.id == id))
    groups_edited_record = query.first()

    if groups_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "privacy": privacy,
            "subject": subject,
            "owner_id": owner_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(groups_edited_record, key, value)

        db.commit()

        db.refresh(groups_edited_record)

        groups_edited_record = (
            groups_edited_record.to_dict()
            if hasattr(groups_edited_record, "to_dict")
            else vars(groups_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"groups_edited_record": groups_edited_record},
    }
    return res


async def delete_groups_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Groups)
    query = query.filter(and_(models.Groups.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        groups_deleted = record_to_delete.to_dict()
    else:
        groups_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"groups_deleted": groups_deleted},
    }
    return res


async def get_message_reactions(
    request: Request,
    db: Session,
):

    query = db.query(models.MessageReactions)

    message_reactions_all = query.all()
    message_reactions_all = (
        [new_data.to_dict() for new_data in message_reactions_all]
        if message_reactions_all
        else message_reactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_all": message_reactions_all},
    }
    return res


async def get_message_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MessageReactions)
    query = query.filter(and_(models.MessageReactions.id == id))

    message_reactions_one = query.first()

    message_reactions_one = (
        (
            message_reactions_one.to_dict()
            if hasattr(message_reactions_one, "to_dict")
            else vars(message_reactions_one)
        )
        if message_reactions_one
        else message_reactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_one": message_reactions_one},
    }
    return res


async def put_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionsId,
):
    id: str = raw_data.id
    group_id: Union[int, float] = raw_data.group_id
    creator_id: Union[int, float] = raw_data.creator_id
    title: str = raw_data.title
    description: str = raw_data.description
    scheduled_at_dt: str = convert_to_datetime(raw_data.scheduled_at_dt)
    location_or_link: str = raw_data.location_or_link
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))
    sessions_edited_record = query.first()

    if sessions_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "group_id": group_id,
            "creator_id": creator_id,
            "description": description,
            "created_at_dt": created_at_dt,
            "scheduled_at_dt": scheduled_at_dt,
            "location_or_link": location_or_link,
        }.items():
            setattr(sessions_edited_record, key, value)

        db.commit()

        db.refresh(sessions_edited_record)

        sessions_edited_record = (
            sessions_edited_record.to_dict()
            if hasattr(sessions_edited_record, "to_dict")
            else vars(sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_edited_record": sessions_edited_record},
    }
    return res


async def delete_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Sessions)
    query = query.filter(and_(models.Sessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        sessions_deleted = record_to_delete.to_dict()
    else:
        sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"sessions_deleted": sessions_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """DfBg_tbPMsGz0-myTn2lkC5qOj9lhlgO90JZ9nLWum0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_messages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessagesId,
):
    id: str = raw_data.id
    group_id: Union[int, float] = raw_data.group_id
    sender_id: Union[int, float] = raw_data.sender_id
    content: str = raw_data.content
    attachment_url: str = raw_data.attachment_url
    pinned: Union[int, float] = raw_data.pinned
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))
    messages_edited_record = query.first()

    if messages_edited_record:
        for key, value in {
            "id": id,
            "pinned": pinned,
            "content": content,
            "group_id": group_id,
            "sender_id": sender_id,
            "created_at_dt": created_at_dt,
            "attachment_url": attachment_url,
        }.items():
            setattr(messages_edited_record, key, value)

        db.commit()

        db.refresh(messages_edited_record)

        messages_edited_record = (
            messages_edited_record.to_dict()
            if hasattr(messages_edited_record, "to_dict")
            else vars(messages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_edited_record": messages_edited_record},
    }
    return res


async def delete_messages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Messages)
    query = query.filter(and_(models.Messages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        messages_deleted = record_to_delete.to_dict()
    else:
        messages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"messages_deleted": messages_deleted},
    }
    return res


async def get_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Assignments)
    query = query.filter(and_(models.Assignments.id == id))

    assignments_one = query.first()

    assignments_one = (
        (
            assignments_one.to_dict()
            if hasattr(assignments_one, "to_dict")
            else vars(assignments_one)
        )
        if assignments_one
        else assignments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assignments_one": assignments_one},
    }
    return res


async def post_assignments(
    request: Request,
    db: Session,
    raw_data: schemas.PostAssignments,
):
    group_id: Union[int, float] = raw_data.group_id
    title: str = raw_data.title
    description: str = raw_data.description
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    status: str = raw_data.status
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "status": status,
        "group_id": group_id,
        "created_by": created_by,
        "description": description,
        "due_date_dt": due_date_dt,
        "created_at_dt": created_at_dt,
    }
    new_assignments = models.Assignments(**record_to_be_added)
    db.add(new_assignments)
    db.commit()
    db.refresh(new_assignments)
    assignments_inserted_record = new_assignments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assignments_inserted_record": assignments_inserted_record},
    }
    return res


async def put_assignments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAssignmentsId,
):
    id: str = raw_data.id
    group_id: Union[int, float] = raw_data.group_id
    title: str = raw_data.title
    description: str = raw_data.description
    due_date_dt: str = convert_to_datetime(raw_data.due_date_dt)
    status: str = raw_data.status
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Assignments)
    query = query.filter(and_(models.Assignments.id == id))
    assignments_edited_record = query.first()

    if assignments_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "status": status,
            "group_id": group_id,
            "created_by": created_by,
            "description": description,
            "due_date_dt": due_date_dt,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(assignments_edited_record, key, value)

        db.commit()

        db.refresh(assignments_edited_record)

        assignments_edited_record = (
            assignments_edited_record.to_dict()
            if hasattr(assignments_edited_record, "to_dict")
            else vars(assignments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assignments_edited_record": assignments_edited_record},
    }
    return res


async def delete_assignments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Assignments)
    query = query.filter(and_(models.Assignments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        assignments_deleted = record_to_delete.to_dict()
    else:
        assignments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assignments_deleted": assignments_deleted},
    }
    return res


async def put_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    type: str = raw_data.type
    payload: str = raw_data.payload
    is_read: Union[int, float] = raw_data.is_read
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))
    notifications_edited_record = query.first()

    if notifications_edited_record:
        for key, value in {
            "id": id,
            "type": type,
            "is_read": is_read,
            "payload": payload,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(notifications_edited_record, key, value)

        db.commit()

        db.refresh(notifications_edited_record)

        notifications_edited_record = (
            notifications_edited_record.to_dict()
            if hasattr(notifications_edited_record, "to_dict")
            else vars(notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_edited_record": notifications_edited_record},
    }
    return res


async def delete_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Notifications)
    query = query.filter(and_(models.Notifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        notifications_deleted = record_to_delete.to_dict()
    else:
        notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"notifications_deleted": notifications_deleted},
    }
    return res


async def put_memberships_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMembershipsId,
):
    id: str = raw_data.id
    group_id: Union[int, float] = raw_data.group_id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    joined_at_dt: str = convert_to_datetime(raw_data.joined_at_dt)

    query = db.query(models.Memberships)
    query = query.filter(and_(models.Memberships.id == id))
    memberships_edited_record = query.first()

    if memberships_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "group_id": group_id,
            "joined_at_dt": joined_at_dt,
        }.items():
            setattr(memberships_edited_record, key, value)

        db.commit()

        db.refresh(memberships_edited_record)

        memberships_edited_record = (
            memberships_edited_record.to_dict()
            if hasattr(memberships_edited_record, "to_dict")
            else vars(memberships_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_edited_record": memberships_edited_record},
    }
    return res


async def delete_memberships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Memberships)
    query = query.filter(and_(models.Memberships.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        memberships_deleted = record_to_delete.to_dict()
    else:
        memberships_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"memberships_deleted": memberships_deleted},
    }
    return res


async def post_assignment_assignees(
    request: Request,
    db: Session,
    raw_data: schemas.PostAssignmentAssignees,
):
    assignment_id: Union[int, float] = raw_data.assignment_id
    user_id: Union[int, float] = raw_data.user_id
    assigned_at_dt: str = convert_to_datetime(raw_data.assigned_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "assignment_id": assignment_id,
        "assigned_at_dt": assigned_at_dt,
    }
    new_assignment_assignees = models.AssignmentAssignees(**record_to_be_added)
    db.add(new_assignment_assignees)
    db.commit()
    db.refresh(new_assignment_assignees)
    assignment_assignees_inserted_record = new_assignment_assignees.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "assignment_assignees_inserted_record": assignment_assignees_inserted_record
        },
    }
    return res


async def put_assignment_assignees_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAssignmentAssigneesId,
):
    id: str = raw_data.id
    assignment_id: Union[int, float] = raw_data.assignment_id
    user_id: Union[int, float] = raw_data.user_id
    assigned_at_dt: str = convert_to_datetime(raw_data.assigned_at_dt)

    query = db.query(models.AssignmentAssignees)
    query = query.filter(and_(models.AssignmentAssignees.id == id))
    assignment_assignees_edited_record = query.first()

    if assignment_assignees_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "assignment_id": assignment_id,
            "assigned_at_dt": assigned_at_dt,
        }.items():
            setattr(assignment_assignees_edited_record, key, value)

        db.commit()

        db.refresh(assignment_assignees_edited_record)

        assignment_assignees_edited_record = (
            assignment_assignees_edited_record.to_dict()
            if hasattr(assignment_assignees_edited_record, "to_dict")
            else vars(assignment_assignees_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "assignment_assignees_edited_record": assignment_assignees_edited_record
        },
    }
    return res


async def delete_assignment_assignees_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AssignmentAssignees)
    query = query.filter(and_(models.AssignmentAssignees.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        assignment_assignees_deleted = record_to_delete.to_dict()
    else:
        assignment_assignees_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"assignment_assignees_deleted": assignment_assignees_deleted},
    }
    return res


async def get_files_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Files)
    query = query.filter(and_(models.Files.id == id))

    files_one = query.first()

    files_one = (
        (files_one.to_dict() if hasattr(files_one, "to_dict") else vars(files_one))
        if files_one
        else files_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"files_one": files_one},
    }
    return res


async def post_files(
    request: Request,
    db: Session,
    raw_data: schemas.PostFiles,
):
    group_id: Union[int, float] = raw_data.group_id
    uploader_id: Union[int, float] = raw_data.uploader_id
    file_name: str = raw_data.file_name
    file_url: str = raw_data.file_url
    file_type: str = raw_data.file_type
    folder: str = raw_data.folder
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)

    record_to_be_added = {
        "folder": folder,
        "file_url": file_url,
        "group_id": group_id,
        "file_name": file_name,
        "file_type": file_type,
        "uploader_id": uploader_id,
        "uploaded_at_dt": uploaded_at_dt,
    }
    new_files = models.Files(**record_to_be_added)
    db.add(new_files)
    db.commit()
    db.refresh(new_files)
    files_inserted_record = new_files.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"files_inserted_record": files_inserted_record},
    }
    return res


async def put_files_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFilesId,
):
    id: str = raw_data.id
    group_id: Union[int, float] = raw_data.group_id
    uploader_id: Union[int, float] = raw_data.uploader_id
    file_name: str = raw_data.file_name
    file_url: str = raw_data.file_url
    file_type: str = raw_data.file_type
    folder: str = raw_data.folder
    uploaded_at_dt: str = convert_to_datetime(raw_data.uploaded_at_dt)

    query = db.query(models.Files)
    query = query.filter(and_(models.Files.id == id))
    files_edited_record = query.first()

    if files_edited_record:
        for key, value in {
            "id": id,
            "folder": folder,
            "file_url": file_url,
            "group_id": group_id,
            "file_name": file_name,
            "file_type": file_type,
            "uploader_id": uploader_id,
            "uploaded_at_dt": uploaded_at_dt,
        }.items():
            setattr(files_edited_record, key, value)

        db.commit()

        db.refresh(files_edited_record)

        files_edited_record = (
            files_edited_record.to_dict()
            if hasattr(files_edited_record, "to_dict")
            else vars(files_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"files_edited_record": files_edited_record},
    }
    return res


async def delete_files_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Files)
    query = query.filter(and_(models.Files.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        files_deleted = record_to_delete.to_dict()
    else:
        files_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"files_deleted": files_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """DfBg_tbPMsGz0-myTn2lkC5qOj9lhlgO90JZ9nLWum0=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "is_verified": is_verified,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "is_verified": is_verified,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_message_reactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostMessageReactions,
):
    message_id: Union[int, float] = raw_data.message_id
    user_id: Union[int, float] = raw_data.user_id
    reaction: str = raw_data.reaction
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "reaction": reaction,
        "message_id": message_id,
        "created_at_dt": created_at_dt,
    }
    new_message_reactions = models.MessageReactions(**record_to_be_added)
    db.add(new_message_reactions)
    db.commit()
    db.refresh(new_message_reactions)
    message_reactions_inserted_record = new_message_reactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "message_reactions_inserted_record": message_reactions_inserted_record
        },
    }
    return res


async def put_message_reactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMessageReactionsId,
):
    id: str = raw_data.id
    message_id: Union[int, float] = raw_data.message_id
    user_id: Union[int, float] = raw_data.user_id
    reaction: str = raw_data.reaction
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MessageReactions)
    query = query.filter(and_(models.MessageReactions.id == id))
    message_reactions_edited_record = query.first()

    if message_reactions_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "reaction": reaction,
            "message_id": message_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(message_reactions_edited_record, key, value)

        db.commit()

        db.refresh(message_reactions_edited_record)

        message_reactions_edited_record = (
            message_reactions_edited_record.to_dict()
            if hasattr(message_reactions_edited_record, "to_dict")
            else vars(message_reactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_edited_record": message_reactions_edited_record},
    }
    return res


async def delete_message_reactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MessageReactions)
    query = query.filter(and_(models.MessageReactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        message_reactions_deleted = record_to_delete.to_dict()
    else:
        message_reactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"message_reactions_deleted": message_reactions_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW0uc3JpdmFzdGF2YSswMDAwMDAwMDJAbm92b3N0YWNrLmNvbSIsICJ1c2VyX2lkIjogIjY2NTQxNGU5MmNiNzRlZTdiNjU4ZTNmMWNkYWRlZTc1IiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIjY2NTQxNGU5MmNiNzRlZTdiNjU4ZTNmMWNkYWRlZTc1IiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgxNzY5NDcwLCAiZXhwaXJ5X3RpbWUiOiAxNzgxNzY5NDcwfRr_-zmhzRRCfqypcfYM-Jlgx8NgGaPppdtYYS9I_2p9dMyETOuE1S2yPk3Qihrh2DpkSrYEuWXFsXmM5E2_AQ8",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://api.beemerbenzbentley.site/sigma/api/v1/sso/auth/google/login?collection_id=coll_cbc79f63708c4824b1d9569852dfb8a4",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """DfBg_tbPMsGz0-myTn2lkC5qOj9lhlgO90JZ9nLWum0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res
