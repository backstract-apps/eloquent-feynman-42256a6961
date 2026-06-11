from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AssignmentAssignees(BaseModel):
    assignment_id: int
    user_id: int
    assigned_at_dt: Optional[Any]=None


class ReadAssignmentAssignees(BaseModel):
    assignment_id: int
    user_id: int
    assigned_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Assignments(BaseModel):
    group_id: int
    title: str
    description: Optional[str]=None
    due_date_dt: Optional[Any]=None
    status: Optional[str]=None
    created_by: int
    created_at_dt: Optional[Any]=None


class ReadAssignments(BaseModel):
    group_id: int
    title: str
    description: Optional[str]=None
    due_date_dt: Optional[Any]=None
    status: Optional[str]=None
    created_by: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Files(BaseModel):
    group_id: int
    uploader_id: int
    file_name: str
    file_url: str
    file_type: Optional[str]=None
    folder: Optional[str]=None
    uploaded_at_dt: Optional[Any]=None


class ReadFiles(BaseModel):
    group_id: int
    uploader_id: int
    file_name: str
    file_url: str
    file_type: Optional[str]=None
    folder: Optional[str]=None
    uploaded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Groups(BaseModel):
    owner_id: int
    name: str
    subject: Optional[str]=None
    privacy: str
    created_at_dt: Optional[Any]=None


class ReadGroups(BaseModel):
    owner_id: int
    name: str
    subject: Optional[str]=None
    privacy: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Memberships(BaseModel):
    group_id: int
    user_id: int
    role: Optional[str]=None
    joined_at_dt: Optional[Any]=None


class ReadMemberships(BaseModel):
    group_id: int
    user_id: int
    role: Optional[str]=None
    joined_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MessageReactions(BaseModel):
    message_id: int
    user_id: int
    reaction: str
    created_at_dt: Optional[Any]=None


class ReadMessageReactions(BaseModel):
    message_id: int
    user_id: int
    reaction: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Messages(BaseModel):
    group_id: int
    sender_id: int
    content: Optional[str]=None
    attachment_url: Optional[str]=None
    pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadMessages(BaseModel):
    group_id: int
    sender_id: int
    content: Optional[str]=None
    attachment_url: Optional[str]=None
    pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Notifications(BaseModel):
    user_id: int
    type: str
    payload: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadNotifications(BaseModel):
    user_id: int
    type: str
    payload: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ProgressEntries(BaseModel):
    user_id: int
    group_id: Optional[Union[int, float]]=None
    study_hours: Optional[float]=None
    logged_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadProgressEntries(BaseModel):
    user_id: int
    group_id: Optional[Union[int, float]]=None
    study_hours: Optional[float]=None
    logged_date_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SessionRsvps(BaseModel):
    session_id: int
    user_id: int
    response: Optional[str]=None
    responded_at_dt: Optional[Any]=None


class ReadSessionRsvps(BaseModel):
    session_id: int
    user_id: int
    response: Optional[str]=None
    responded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Sessions(BaseModel):
    group_id: int
    creator_id: int
    title: str
    description: Optional[str]=None
    scheduled_at_dt: Any
    location_or_link: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSessions(BaseModel):
    group_id: int
    creator_id: int
    title: str
    description: Optional[str]=None
    scheduled_at_dt: Any
    location_or_link: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostNotifications(BaseModel):
    user_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=50)
    payload: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostSessionRsvps(BaseModel):
    session_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    response: Optional[str]=None
    responded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMemberships(BaseModel):
    group_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    role: Optional[str]=None
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessions(BaseModel):
    group_id: Union[int, float] = Field(...)
    creator_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    description: Optional[str]=None
    scheduled_at_dt: str = Field(..., max_length=100)
    location_or_link: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionRsvpsId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    response: Optional[str]=None
    responded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostProgressEntries(BaseModel):
    user_id: Union[int, float] = Field(...)
    group_id: Optional[Union[int, float]]=None
    study_hours: Optional[Any]=None
    logged_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProgressEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    group_id: Optional[Union[int, float]]=None
    study_hours: Optional[Any]=None
    logged_date_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMessages(BaseModel):
    group_id: Union[int, float] = Field(...)
    sender_id: Union[int, float] = Field(...)
    content: Optional[str]=None
    attachment_url: Optional[str]=None
    pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGroups(BaseModel):
    owner_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    subject: Optional[str]=None
    privacy: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGroupsId(BaseModel):
    id: str = Field(..., max_length=100)
    owner_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    subject: Optional[str]=None
    privacy: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    group_id: Union[int, float] = Field(...)
    creator_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    description: Optional[str]=None
    scheduled_at_dt: str = Field(..., max_length=100)
    location_or_link: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMessagesId(BaseModel):
    id: str = Field(..., max_length=100)
    group_id: Union[int, float] = Field(...)
    sender_id: Union[int, float] = Field(...)
    content: Optional[str]=None
    attachment_url: Optional[str]=None
    pinned: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAssignments(BaseModel):
    group_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    description: Optional[str]=None
    due_date_dt: Optional[str]=None
    status: Optional[str]=None
    created_by: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAssignmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    group_id: Union[int, float] = Field(...)
    title: str = Field(..., max_length=200)
    description: Optional[str]=None
    due_date_dt: Optional[str]=None
    status: Optional[str]=None
    created_by: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNotificationsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    type: str = Field(..., max_length=50)
    payload: Optional[str]=None
    is_read: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMembershipsId(BaseModel):
    id: str = Field(..., max_length=100)
    group_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    role: Optional[str]=None
    joined_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAssignmentAssignees(BaseModel):
    assignment_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    assigned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAssignmentAssigneesId(BaseModel):
    id: str = Field(..., max_length=100)
    assignment_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    assigned_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostFiles(BaseModel):
    group_id: Union[int, float] = Field(...)
    uploader_id: Union[int, float] = Field(...)
    file_name: str = Field(..., max_length=255)
    file_url: str = Field(..., max_length=255)
    file_type: Optional[str]=None
    folder: Optional[str]=None
    uploaded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFilesId(BaseModel):
    id: str = Field(..., max_length=100)
    group_id: Union[int, float] = Field(...)
    uploader_id: Union[int, float] = Field(...)
    file_name: str = Field(..., max_length=255)
    file_url: str = Field(..., max_length=255)
    file_type: Optional[str]=None
    folder: Optional[str]=None
    uploaded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMessageReactions(BaseModel):
    message_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    reaction: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMessageReactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    message_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    reaction: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for get_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAssignmentAssigneesIdQueryParams(BaseModel):
    """Query parameter validation for get_assignment_assignees_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGroupsIdQueryParams(BaseModel):
    """Query parameter validation for get_groups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionRsvpsIdQueryParams(BaseModel):
    """Query parameter validation for get_session_rsvps_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMembershipsIdQueryParams(BaseModel):
    """Query parameter validation for get_memberships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionRsvpsIdQueryParams(BaseModel):
    """Query parameter validation for delete_session_rsvps_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProgressEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_progress_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProgressEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_progress_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMessagesIdQueryParams(BaseModel):
    """Query parameter validation for get_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGroupsIdQueryParams(BaseModel):
    """Query parameter validation for delete_groups_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMessageReactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_message_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMessagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_messages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAssignmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_assignments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNotificationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_notifications_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMembershipsIdQueryParams(BaseModel):
    """Query parameter validation for delete_memberships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAssignmentAssigneesIdQueryParams(BaseModel):
    """Query parameter validation for delete_assignment_assignees_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFilesIdQueryParams(BaseModel):
    """Query parameter validation for get_files_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_files_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMessageReactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_message_reactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
