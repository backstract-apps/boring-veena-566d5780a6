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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJldmVnaWJvdC5jb2xsYWJAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiM2YxN2E2YmIyNDZkNDI4MWI2MTYwMWJjOTM1YTUyYzYiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiRXZlZ2lib3RUaGUgUm9ib3RpYyBJbmQiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODM5NTE3ODgsICJleHBpcnlfdGltZSI6IDE3ODM5NTE3ODh983oHPKVzTmzJEYWxwIrvuG5a8dYLZmEtA7p_fspGYVZoEd4FFnGwhmOtT4eqQMvStS8nyOf_GLRIB4X2zYdCBA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_aa4bc4132a324c0c99f5993e37d27e98",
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


async def get_promo_coupons(
    request: Request,
    db: Session,
):

    query = db.query(models.PromoCoupons)

    promo_coupons_all = query.all()
    promo_coupons_all = (
        [new_data.to_dict() for new_data in promo_coupons_all]
        if promo_coupons_all
        else promo_coupons_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_coupons_all": promo_coupons_all},
    }
    return res


async def get_promo_coupons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PromoCoupons)
    query = query.filter(and_(models.PromoCoupons.id == id))

    promo_coupons_one = query.first()

    promo_coupons_one = (
        (
            promo_coupons_one.to_dict()
            if hasattr(promo_coupons_one, "to_dict")
            else vars(promo_coupons_one)
        )
        if promo_coupons_one
        else promo_coupons_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_coupons_one": promo_coupons_one},
    }
    return res


async def post_promo_coupons(
    request: Request,
    db: Session,
    raw_data: schemas.PostPromoCoupons,
):
    code: str = raw_data.code
    type: str = raw_data.type
    discount_amount: float = raw_data.discount_amount
    min_order_amount: float = raw_data.min_order_amount
    valid_from_dt: str = convert_to_datetime(raw_data.valid_from_dt)
    valid_until_dt: str = convert_to_datetime(raw_data.valid_until_dt)
    is_active: Union[int, float] = raw_data.is_active
    usage_limit: Union[int, float] = raw_data.usage_limit
    used_count: Union[int, float] = raw_data.used_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "code": code,
        "type": type,
        "is_active": is_active,
        "used_count": used_count,
        "usage_limit": usage_limit,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "valid_from_dt": valid_from_dt,
        "valid_until_dt": valid_until_dt,
        "discount_amount": discount_amount,
        "min_order_amount": min_order_amount,
    }
    new_promo_coupons = models.PromoCoupons(**record_to_be_added)
    db.add(new_promo_coupons)
    db.commit()
    db.refresh(new_promo_coupons)
    promo_coupons_inserted_record = new_promo_coupons.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_coupons_inserted_record": promo_coupons_inserted_record},
    }
    return res


async def get_purchase_order_items(
    request: Request,
    db: Session,
):

    query = db.query(models.PurchaseOrderItems)

    purchase_order_items_all = query.all()
    purchase_order_items_all = (
        [new_data.to_dict() for new_data in purchase_order_items_all]
        if purchase_order_items_all
        else purchase_order_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_order_items_all": purchase_order_items_all},
    }
    return res


async def get_menu_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.MenuCategories)

    menu_categories_all = query.all()
    menu_categories_all = (
        [new_data.to_dict() for new_data in menu_categories_all]
        if menu_categories_all
        else menu_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_categories_all": menu_categories_all},
    }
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


async def get_user_notifications(
    request: Request,
    db: Session,
):

    query = db.query(models.UserNotifications)

    user_notifications_all = query.all()
    user_notifications_all = (
        [new_data.to_dict() for new_data in user_notifications_all]
        if user_notifications_all
        else user_notifications_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notifications_all": user_notifications_all},
    }
    return res


async def get_user_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserNotifications)
    query = query.filter(and_(models.UserNotifications.id == id))

    user_notifications_one = query.first()

    user_notifications_one = (
        (
            user_notifications_one.to_dict()
            if hasattr(user_notifications_one, "to_dict")
            else vars(user_notifications_one)
        )
        if user_notifications_one
        else user_notifications_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notifications_one": user_notifications_one},
    }
    return res


async def post_user_notifications(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserNotifications,
):
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    message: str = raw_data.message
    read_status: Union[int, float] = raw_data.read_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "title": title,
        "message": message,
        "user_id": user_id,
        "read_status": read_status,
        "created_at_dt": created_at_dt,
    }
    new_user_notifications = models.UserNotifications(**record_to_be_added)
    db.add(new_user_notifications)
    db.commit()
    db.refresh(new_user_notifications)
    user_notifications_inserted_record = new_user_notifications.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "user_notifications_inserted_record": user_notifications_inserted_record
        },
    }
    return res


async def put_user_notifications_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserNotificationsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    title: str = raw_data.title
    message: str = raw_data.message
    read_status: Union[int, float] = raw_data.read_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserNotifications)
    query = query.filter(and_(models.UserNotifications.id == id))
    user_notifications_edited_record = query.first()

    if user_notifications_edited_record:
        for key, value in {
            "id": id,
            "title": title,
            "message": message,
            "user_id": user_id,
            "read_status": read_status,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_notifications_edited_record, key, value)

        db.commit()

        db.refresh(user_notifications_edited_record)

        user_notifications_edited_record = (
            user_notifications_edited_record.to_dict()
            if hasattr(user_notifications_edited_record, "to_dict")
            else vars(user_notifications_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notifications_edited_record": user_notifications_edited_record},
    }
    return res


async def delete_user_notifications_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserNotifications)
    query = query.filter(and_(models.UserNotifications.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_notifications_deleted = record_to_delete.to_dict()
    else:
        user_notifications_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_notifications_deleted": user_notifications_deleted},
    }
    return res


async def put_promo_coupons_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPromoCouponsId,
):
    id: str = raw_data.id
    code: str = raw_data.code
    type: str = raw_data.type
    discount_amount: float = raw_data.discount_amount
    min_order_amount: float = raw_data.min_order_amount
    valid_from_dt: str = convert_to_datetime(raw_data.valid_from_dt)
    valid_until_dt: str = convert_to_datetime(raw_data.valid_until_dt)
    is_active: Union[int, float] = raw_data.is_active
    usage_limit: Union[int, float] = raw_data.usage_limit
    used_count: Union[int, float] = raw_data.used_count
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PromoCoupons)
    query = query.filter(and_(models.PromoCoupons.id == id))
    promo_coupons_edited_record = query.first()

    if promo_coupons_edited_record:
        for key, value in {
            "id": id,
            "code": code,
            "type": type,
            "is_active": is_active,
            "used_count": used_count,
            "usage_limit": usage_limit,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "valid_from_dt": valid_from_dt,
            "valid_until_dt": valid_until_dt,
            "discount_amount": discount_amount,
            "min_order_amount": min_order_amount,
        }.items():
            setattr(promo_coupons_edited_record, key, value)

        db.commit()

        db.refresh(promo_coupons_edited_record)

        promo_coupons_edited_record = (
            promo_coupons_edited_record.to_dict()
            if hasattr(promo_coupons_edited_record, "to_dict")
            else vars(promo_coupons_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_coupons_edited_record": promo_coupons_edited_record},
    }
    return res


async def delete_promo_coupons_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PromoCoupons)
    query = query.filter(and_(models.PromoCoupons.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        promo_coupons_deleted = record_to_delete.to_dict()
    else:
        promo_coupons_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_coupons_deleted": promo_coupons_deleted},
    }
    return res


async def get_menu_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MenuCategories)
    query = query.filter(and_(models.MenuCategories.id == id))

    menu_categories_one = query.first()

    menu_categories_one = (
        (
            menu_categories_one.to_dict()
            if hasattr(menu_categories_one, "to_dict")
            else vars(menu_categories_one)
        )
        if menu_categories_one
        else menu_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_categories_one": menu_categories_one},
    }
    return res


async def post_menu_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostMenuCategories,
):
    name: str = raw_data.name
    image_url: str = raw_data.image_url
    display_order: Union[int, float] = raw_data.display_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "image_url": image_url,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
        "updated_at_dt": updated_at_dt,
    }
    new_menu_categories = models.MenuCategories(**record_to_be_added)
    db.add(new_menu_categories)
    db.commit()
    db.refresh(new_menu_categories)
    menu_categories_inserted_record = new_menu_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_categories_inserted_record": menu_categories_inserted_record},
    }
    return res


async def put_menu_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMenuCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    image_url: str = raw_data.image_url
    display_order: Union[int, float] = raw_data.display_order
    is_active: Union[int, float] = raw_data.is_active
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.MenuCategories)
    query = query.filter(and_(models.MenuCategories.id == id))
    menu_categories_edited_record = query.first()

    if menu_categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "image_url": image_url,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(menu_categories_edited_record, key, value)

        db.commit()

        db.refresh(menu_categories_edited_record)

        menu_categories_edited_record = (
            menu_categories_edited_record.to_dict()
            if hasattr(menu_categories_edited_record, "to_dict")
            else vars(menu_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_categories_edited_record": menu_categories_edited_record},
    }
    return res


async def delete_menu_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MenuCategories)
    query = query.filter(and_(models.MenuCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        menu_categories_deleted = record_to_delete.to_dict()
    else:
        menu_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_categories_deleted": menu_categories_deleted},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    addresses_json: str = raw_data.addresses_json
    avatar_url: str = raw_data.avatar_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "phone": phone,
        "user_id": user_id,
        "full_name": full_name,
        "avatar_url": avatar_url,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "addresses_json": addresses_json,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    full_name: str = raw_data.full_name
    phone: str = raw_data.phone
    addresses_json: str = raw_data.addresses_json
    avatar_url: str = raw_data.avatar_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "phone": phone,
            "user_id": user_id,
            "full_name": full_name,
            "avatar_url": avatar_url,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "addresses_json": addresses_json,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_promo_banners(
    request: Request,
    db: Session,
):

    query = db.query(models.PromoBanners)

    promo_banners_all = query.all()
    promo_banners_all = (
        [new_data.to_dict() for new_data in promo_banners_all]
        if promo_banners_all
        else promo_banners_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_banners_all": promo_banners_all},
    }
    return res


async def get_purchase_orders(
    request: Request,
    db: Session,
):

    query = db.query(models.PurchaseOrders)

    purchase_orders_all = query.all()
    purchase_orders_all = (
        [new_data.to_dict() for new_data in purchase_orders_all]
        if purchase_orders_all
        else purchase_orders_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_all": purchase_orders_all},
    }
    return res


async def get_purchase_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PurchaseOrders)
    query = query.filter(and_(models.PurchaseOrders.id == id))

    purchase_orders_one = query.first()

    purchase_orders_one = (
        (
            purchase_orders_one.to_dict()
            if hasattr(purchase_orders_one, "to_dict")
            else vars(purchase_orders_one)
        )
        if purchase_orders_one
        else purchase_orders_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_one": purchase_orders_one},
    }
    return res


async def get_promo_banners_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PromoBanners)
    query = query.filter(and_(models.PromoBanners.id == id))

    promo_banners_one = query.first()

    promo_banners_one = (
        (
            promo_banners_one.to_dict()
            if hasattr(promo_banners_one, "to_dict")
            else vars(promo_banners_one)
        )
        if promo_banners_one
        else promo_banners_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_banners_one": promo_banners_one},
    }
    return res


async def post_promo_banners(
    request: Request,
    db: Session,
    raw_data: schemas.PostPromoBanners,
):
    image_url: str = raw_data.image_url
    link_url: str = raw_data.link_url
    is_active: Union[int, float] = raw_data.is_active
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "link_url": link_url,
        "image_url": image_url,
        "is_active": is_active,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
        "updated_at_dt": updated_at_dt,
    }
    new_promo_banners = models.PromoBanners(**record_to_be_added)
    db.add(new_promo_banners)
    db.commit()
    db.refresh(new_promo_banners)
    promo_banners_inserted_record = new_promo_banners.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_banners_inserted_record": promo_banners_inserted_record},
    }
    return res


async def get_purchase_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PurchaseOrderItems)
    query = query.filter(and_(models.PurchaseOrderItems.id == id))

    purchase_order_items_one = query.first()

    purchase_order_items_one = (
        (
            purchase_order_items_one.to_dict()
            if hasattr(purchase_order_items_one, "to_dict")
            else vars(purchase_order_items_one)
        )
        if purchase_order_items_one
        else purchase_order_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_order_items_one": purchase_order_items_one},
    }
    return res


async def post_purchase_order_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostPurchaseOrderItems,
):
    purchase_order_id: Union[int, float] = raw_data.purchase_order_id
    product_id: Union[int, float] = raw_data.product_id
    product_name_snapshot: str = raw_data.product_name_snapshot
    variant_name: str = raw_data.variant_name
    toppings_json: str = raw_data.toppings_json
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "quantity": quantity,
        "product_id": product_id,
        "unit_price": unit_price,
        "variant_name": variant_name,
        "created_at_dt": created_at_dt,
        "toppings_json": toppings_json,
        "purchase_order_id": purchase_order_id,
        "product_name_snapshot": product_name_snapshot,
    }
    new_purchase_order_items = models.PurchaseOrderItems(**record_to_be_added)
    db.add(new_purchase_order_items)
    db.commit()
    db.refresh(new_purchase_order_items)
    purchase_order_items_inserted_record = new_purchase_order_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "purchase_order_items_inserted_record": purchase_order_items_inserted_record
        },
    }
    return res


async def put_purchase_order_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPurchaseOrderItemsId,
):
    id: str = raw_data.id
    purchase_order_id: Union[int, float] = raw_data.purchase_order_id
    product_id: Union[int, float] = raw_data.product_id
    product_name_snapshot: str = raw_data.product_name_snapshot
    variant_name: str = raw_data.variant_name
    toppings_json: str = raw_data.toppings_json
    quantity: Union[int, float] = raw_data.quantity
    unit_price: float = raw_data.unit_price
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PurchaseOrderItems)
    query = query.filter(and_(models.PurchaseOrderItems.id == id))
    purchase_order_items_edited_record = query.first()

    if purchase_order_items_edited_record:
        for key, value in {
            "id": id,
            "quantity": quantity,
            "product_id": product_id,
            "unit_price": unit_price,
            "variant_name": variant_name,
            "created_at_dt": created_at_dt,
            "toppings_json": toppings_json,
            "purchase_order_id": purchase_order_id,
            "product_name_snapshot": product_name_snapshot,
        }.items():
            setattr(purchase_order_items_edited_record, key, value)

        db.commit()

        db.refresh(purchase_order_items_edited_record)

        purchase_order_items_edited_record = (
            purchase_order_items_edited_record.to_dict()
            if hasattr(purchase_order_items_edited_record, "to_dict")
            else vars(purchase_order_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "purchase_order_items_edited_record": purchase_order_items_edited_record
        },
    }
    return res


async def delete_purchase_order_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PurchaseOrderItems)
    query = query.filter(and_(models.PurchaseOrderItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        purchase_order_items_deleted = record_to_delete.to_dict()
    else:
        purchase_order_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_order_items_deleted": purchase_order_items_deleted},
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

    secret_key = """ZLjDCss3GKrwPQE3jQN8Ez1EPXURzWTex4vNO67o24Q="""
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


async def get_product_reviews(
    request: Request,
    db: Session,
):

    query = db.query(models.ProductReviews)

    product_reviews_all = query.all()
    product_reviews_all = (
        [new_data.to_dict() for new_data in product_reviews_all]
        if product_reviews_all
        else product_reviews_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_all": product_reviews_all},
    }
    return res


async def get_product_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductReviews)
    query = query.filter(and_(models.ProductReviews.id == id))

    product_reviews_one = query.first()

    product_reviews_one = (
        (
            product_reviews_one.to_dict()
            if hasattr(product_reviews_one, "to_dict")
            else vars(product_reviews_one)
        )
        if product_reviews_one
        else product_reviews_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_one": product_reviews_one},
    }
    return res


async def post_product_reviews(
    request: Request,
    db: Session,
    raw_data: schemas.PostProductReviews,
):
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "rating": rating,
        "comment": comment,
        "user_id": user_id,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
    }
    new_product_reviews = models.ProductReviews(**record_to_be_added)
    db.add(new_product_reviews)
    db.commit()
    db.refresh(new_product_reviews)
    product_reviews_inserted_record = new_product_reviews.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_inserted_record": product_reviews_inserted_record},
    }
    return res


async def put_product_reviews_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProductReviewsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    rating: Union[int, float] = raw_data.rating
    comment: str = raw_data.comment
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.ProductReviews)
    query = query.filter(and_(models.ProductReviews.id == id))
    product_reviews_edited_record = query.first()

    if product_reviews_edited_record:
        for key, value in {
            "id": id,
            "rating": rating,
            "comment": comment,
            "user_id": user_id,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(product_reviews_edited_record, key, value)

        db.commit()

        db.refresh(product_reviews_edited_record)

        product_reviews_edited_record = (
            product_reviews_edited_record.to_dict()
            if hasattr(product_reviews_edited_record, "to_dict")
            else vars(product_reviews_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_edited_record": product_reviews_edited_record},
    }
    return res


async def delete_product_reviews_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ProductReviews)
    query = query.filter(and_(models.ProductReviews.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        product_reviews_deleted = record_to_delete.to_dict()
    else:
        product_reviews_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"product_reviews_deleted": product_reviews_deleted},
    }
    return res


async def get_user_favorites(
    request: Request,
    db: Session,
):

    query = db.query(models.UserFavorites)

    user_favorites_all = query.all()
    user_favorites_all = (
        [new_data.to_dict() for new_data in user_favorites_all]
        if user_favorites_all
        else user_favorites_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_favorites_all": user_favorites_all},
    }
    return res


async def get_user_favorites_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserFavorites)
    query = query.filter(and_(models.UserFavorites.id == id))

    user_favorites_one = query.first()

    user_favorites_one = (
        (
            user_favorites_one.to_dict()
            if hasattr(user_favorites_one, "to_dict")
            else vars(user_favorites_one)
        )
        if user_favorites_one
        else user_favorites_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_favorites_one": user_favorites_one},
    }
    return res


async def post_user_favorites(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserFavorites,
):
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "product_id": product_id,
        "created_at_dt": created_at_dt,
    }
    new_user_favorites = models.UserFavorites(**record_to_be_added)
    db.add(new_user_favorites)
    db.commit()
    db.refresh(new_user_favorites)
    user_favorites_inserted_record = new_user_favorites.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_favorites_inserted_record": user_favorites_inserted_record},
    }
    return res


async def put_user_favorites_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserFavoritesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    product_id: Union[int, float] = raw_data.product_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UserFavorites)
    query = query.filter(and_(models.UserFavorites.id == id))
    user_favorites_edited_record = query.first()

    if user_favorites_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "product_id": product_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(user_favorites_edited_record, key, value)

        db.commit()

        db.refresh(user_favorites_edited_record)

        user_favorites_edited_record = (
            user_favorites_edited_record.to_dict()
            if hasattr(user_favorites_edited_record, "to_dict")
            else vars(user_favorites_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_favorites_edited_record": user_favorites_edited_record},
    }
    return res


async def put_promo_banners_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPromoBannersId,
):
    id: str = raw_data.id
    image_url: str = raw_data.image_url
    link_url: str = raw_data.link_url
    is_active: Union[int, float] = raw_data.is_active
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PromoBanners)
    query = query.filter(and_(models.PromoBanners.id == id))
    promo_banners_edited_record = query.first()

    if promo_banners_edited_record:
        for key, value in {
            "id": id,
            "link_url": link_url,
            "image_url": image_url,
            "is_active": is_active,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(promo_banners_edited_record, key, value)

        db.commit()

        db.refresh(promo_banners_edited_record)

        promo_banners_edited_record = (
            promo_banners_edited_record.to_dict()
            if hasattr(promo_banners_edited_record, "to_dict")
            else vars(promo_banners_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_banners_edited_record": promo_banners_edited_record},
    }
    return res


async def delete_promo_banners_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PromoBanners)
    query = query.filter(and_(models.PromoBanners.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        promo_banners_deleted = record_to_delete.to_dict()
    else:
        promo_banners_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"promo_banners_deleted": promo_banners_deleted},
    }
    return res


async def post_purchase_orders(
    request: Request,
    db: Session,
    raw_data: schemas.PostPurchaseOrders,
):
    user_id: Union[int, float] = raw_data.user_id
    status: str = raw_data.status
    subtotal: float = raw_data.subtotal
    discount_amount: float = raw_data.discount_amount
    delivery_fee: float = raw_data.delivery_fee
    total_amount: float = raw_data.total_amount
    coupon_code: str = raw_data.coupon_code
    delivery_address_json: str = raw_data.delivery_address_json
    payment_method: str = raw_data.payment_method
    payment_status: str = raw_data.payment_status
    razorpay_order_id: str = raw_data.razorpay_order_id
    estimated_delivery_dt: str = convert_to_datetime(raw_data.estimated_delivery_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "subtotal": subtotal,
        "coupon_code": coupon_code,
        "delivery_fee": delivery_fee,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "payment_method": payment_method,
        "payment_status": payment_status,
        "discount_amount": discount_amount,
        "razorpay_order_id": razorpay_order_id,
        "delivery_address_json": delivery_address_json,
        "estimated_delivery_dt": estimated_delivery_dt,
    }
    new_purchase_orders = models.PurchaseOrders(**record_to_be_added)
    db.add(new_purchase_orders)
    db.commit()
    db.refresh(new_purchase_orders)
    purchase_orders_inserted_record = new_purchase_orders.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_inserted_record": purchase_orders_inserted_record},
    }
    return res


async def put_purchase_orders_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPurchaseOrdersId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    status: str = raw_data.status
    subtotal: float = raw_data.subtotal
    discount_amount: float = raw_data.discount_amount
    delivery_fee: float = raw_data.delivery_fee
    total_amount: float = raw_data.total_amount
    coupon_code: str = raw_data.coupon_code
    delivery_address_json: str = raw_data.delivery_address_json
    payment_method: str = raw_data.payment_method
    payment_status: str = raw_data.payment_status
    razorpay_order_id: str = raw_data.razorpay_order_id
    estimated_delivery_dt: str = convert_to_datetime(raw_data.estimated_delivery_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PurchaseOrders)
    query = query.filter(and_(models.PurchaseOrders.id == id))
    purchase_orders_edited_record = query.first()

    if purchase_orders_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "subtotal": subtotal,
            "coupon_code": coupon_code,
            "delivery_fee": delivery_fee,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "payment_method": payment_method,
            "payment_status": payment_status,
            "discount_amount": discount_amount,
            "razorpay_order_id": razorpay_order_id,
            "delivery_address_json": delivery_address_json,
            "estimated_delivery_dt": estimated_delivery_dt,
        }.items():
            setattr(purchase_orders_edited_record, key, value)

        db.commit()

        db.refresh(purchase_orders_edited_record)

        purchase_orders_edited_record = (
            purchase_orders_edited_record.to_dict()
            if hasattr(purchase_orders_edited_record, "to_dict")
            else vars(purchase_orders_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_edited_record": purchase_orders_edited_record},
    }
    return res


async def delete_purchase_orders_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PurchaseOrders)
    query = query.filter(and_(models.PurchaseOrders.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        purchase_orders_deleted = record_to_delete.to_dict()
    else:
        purchase_orders_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"purchase_orders_deleted": purchase_orders_deleted},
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

    secret_key = """ZLjDCss3GKrwPQE3jQN8Ez1EPXURzWTex4vNO67o24Q="""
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


async def delete_user_favorites_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserFavorites)
    query = query.filter(and_(models.UserFavorites.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_favorites_deleted = record_to_delete.to_dict()
    else:
        user_favorites_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_favorites_deleted": user_favorites_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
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


async def get_menu_products(
    request: Request,
    db: Session,
):

    query = db.query(models.MenuProducts)

    menu_products_all = query.all()
    menu_products_all = (
        [new_data.to_dict() for new_data in menu_products_all]
        if menu_products_all
        else menu_products_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_products_all": menu_products_all},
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
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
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


async def get_menu_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MenuProducts)
    query = query.filter(and_(models.MenuProducts.id == id))

    menu_products_one = query.first()

    menu_products_one = (
        (
            menu_products_one.to_dict()
            if hasattr(menu_products_one, "to_dict")
            else vars(menu_products_one)
        )
        if menu_products_one
        else menu_products_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_products_one": menu_products_one},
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


async def post_menu_products(
    request: Request,
    db: Session,
    raw_data: schemas.PostMenuProducts,
):
    category_id: Union[int, float] = raw_data.category_id
    name: str = raw_data.name
    description: str = raw_data.description
    base_price: float = raw_data.base_price
    image_url: str = raw_data.image_url
    is_available: Union[int, float] = raw_data.is_available
    is_featured: Union[int, float] = raw_data.is_featured
    discount_percent: Union[int, float] = raw_data.discount_percent
    avg_rating: float = raw_data.avg_rating
    variants_json: str = raw_data.variants_json
    toppings_json: str = raw_data.toppings_json
    tags_json: str = raw_data.tags_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "image_url": image_url,
        "tags_json": tags_json,
        "avg_rating": avg_rating,
        "base_price": base_price,
        "category_id": category_id,
        "description": description,
        "is_featured": is_featured,
        "is_available": is_available,
        "created_at_dt": created_at_dt,
        "toppings_json": toppings_json,
        "updated_at_dt": updated_at_dt,
        "variants_json": variants_json,
        "discount_percent": discount_percent,
    }
    new_menu_products = models.MenuProducts(**record_to_be_added)
    db.add(new_menu_products)
    db.commit()
    db.refresh(new_menu_products)
    menu_products_inserted_record = new_menu_products.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_products_inserted_record": menu_products_inserted_record},
    }
    return res


async def put_menu_products_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMenuProductsId,
):
    id: str = raw_data.id
    category_id: Union[int, float] = raw_data.category_id
    name: str = raw_data.name
    description: str = raw_data.description
    base_price: float = raw_data.base_price
    image_url: str = raw_data.image_url
    is_available: Union[int, float] = raw_data.is_available
    is_featured: Union[int, float] = raw_data.is_featured
    discount_percent: Union[int, float] = raw_data.discount_percent
    avg_rating: float = raw_data.avg_rating
    variants_json: str = raw_data.variants_json
    toppings_json: str = raw_data.toppings_json
    tags_json: str = raw_data.tags_json
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.MenuProducts)
    query = query.filter(and_(models.MenuProducts.id == id))
    menu_products_edited_record = query.first()

    if menu_products_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "image_url": image_url,
            "tags_json": tags_json,
            "avg_rating": avg_rating,
            "base_price": base_price,
            "category_id": category_id,
            "description": description,
            "is_featured": is_featured,
            "is_available": is_available,
            "created_at_dt": created_at_dt,
            "toppings_json": toppings_json,
            "updated_at_dt": updated_at_dt,
            "variants_json": variants_json,
            "discount_percent": discount_percent,
        }.items():
            setattr(menu_products_edited_record, key, value)

        db.commit()

        db.refresh(menu_products_edited_record)

        menu_products_edited_record = (
            menu_products_edited_record.to_dict()
            if hasattr(menu_products_edited_record, "to_dict")
            else vars(menu_products_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_products_edited_record": menu_products_edited_record},
    }
    return res


async def delete_menu_products_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MenuProducts)
    query = query.filter(and_(models.MenuProducts.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        menu_products_deleted = record_to_delete.to_dict()
    else:
        menu_products_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"menu_products_deleted": menu_products_deleted},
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
            """ZLjDCss3GKrwPQE3jQN8Ez1EPXURzWTex4vNO67o24Q=""",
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
