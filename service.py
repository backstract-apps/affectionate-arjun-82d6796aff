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


async def put_level_thresholds_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutLevelThresholdsId,
):
    id: str = raw_data.id
    level: Union[int, float] = raw_data.level
    xp_required: Union[int, float] = raw_data.xp_required
    cumulative_xp: Union[int, float] = raw_data.cumulative_xp
    coin_reward: Union[int, float] = raw_data.coin_reward
    unlocks_car_id: Union[int, float] = raw_data.unlocks_car_id
    badge_title: str = raw_data.badge_title

    query = db.query(models.LevelThresholds)
    query = query.filter(and_(models.LevelThresholds.id == id))
    level_thresholds_edited_record = query.first()

    if level_thresholds_edited_record:
        for key, value in {
            "id": id,
            "level": level,
            "badge_title": badge_title,
            "coin_reward": coin_reward,
            "xp_required": xp_required,
            "cumulative_xp": cumulative_xp,
            "unlocks_car_id": unlocks_car_id,
        }.items():
            setattr(level_thresholds_edited_record, key, value)

        db.commit()

        db.refresh(level_thresholds_edited_record)

        level_thresholds_edited_record = (
            level_thresholds_edited_record.to_dict()
            if hasattr(level_thresholds_edited_record, "to_dict")
            else vars(level_thresholds_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"level_thresholds_edited_record": level_thresholds_edited_record},
    }
    return res


async def get_player_achievements(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerAchievements)

    player_achievements_all = query.all()
    player_achievements_all = (
        [new_data.to_dict() for new_data in player_achievements_all]
        if player_achievements_all
        else player_achievements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_achievements_all": player_achievements_all},
    }
    return res


async def get_level_thresholds(
    request: Request,
    db: Session,
):

    query = db.query(models.LevelThresholds)

    level_thresholds_all = query.all()
    level_thresholds_all = (
        [new_data.to_dict() for new_data in level_thresholds_all]
        if level_thresholds_all
        else level_thresholds_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"level_thresholds_all": level_thresholds_all},
    }
    return res


async def get_level_thresholds_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LevelThresholds)
    query = query.filter(and_(models.LevelThresholds.id == id))

    level_thresholds_one = query.first()

    level_thresholds_one = (
        (
            level_thresholds_one.to_dict()
            if hasattr(level_thresholds_one, "to_dict")
            else vars(level_thresholds_one)
        )
        if level_thresholds_one
        else level_thresholds_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"level_thresholds_one": level_thresholds_one},
    }
    return res


async def post_level_thresholds(
    request: Request,
    db: Session,
    raw_data: schemas.PostLevelThresholds,
):
    level: Union[int, float] = raw_data.level
    xp_required: Union[int, float] = raw_data.xp_required
    cumulative_xp: Union[int, float] = raw_data.cumulative_xp
    coin_reward: Union[int, float] = raw_data.coin_reward
    unlocks_car_id: Union[int, float] = raw_data.unlocks_car_id
    badge_title: str = raw_data.badge_title

    record_to_be_added = {
        "level": level,
        "badge_title": badge_title,
        "coin_reward": coin_reward,
        "xp_required": xp_required,
        "cumulative_xp": cumulative_xp,
        "unlocks_car_id": unlocks_car_id,
    }
    new_level_thresholds = models.LevelThresholds(**record_to_be_added)
    db.add(new_level_thresholds)
    db.commit()
    db.refresh(new_level_thresholds)
    level_thresholds_inserted_record = new_level_thresholds.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"level_thresholds_inserted_record": level_thresholds_inserted_record},
    }
    return res


async def get_race_scores(
    request: Request,
    db: Session,
):

    query = db.query(models.RaceScores)

    race_scores_all = query.all()
    race_scores_all = (
        [new_data.to_dict() for new_data in race_scores_all]
        if race_scores_all
        else race_scores_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"race_scores_all": race_scores_all},
    }
    return res


async def get_race_scores_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RaceScores)
    query = query.filter(and_(models.RaceScores.id == id))

    race_scores_one = query.first()

    race_scores_one = (
        (
            race_scores_one.to_dict()
            if hasattr(race_scores_one, "to_dict")
            else vars(race_scores_one)
        )
        if race_scores_one
        else race_scores_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"race_scores_one": race_scores_one},
    }
    return res


async def get_personal_bests(
    request: Request,
    db: Session,
):

    query = db.query(models.PersonalBests)

    personal_bests_all = query.all()
    personal_bests_all = (
        [new_data.to_dict() for new_data in personal_bests_all]
        if personal_bests_all
        else personal_bests_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"personal_bests_all": personal_bests_all},
    }
    return res


async def get_cars(
    request: Request,
    db: Session,
):

    query = db.query(models.Cars)

    cars_all = query.all()
    cars_all = [new_data.to_dict() for new_data in cars_all] if cars_all else cars_all

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cars_all": cars_all},
    }
    return res


async def get_cars_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Cars)
    query = query.filter(and_(models.Cars.id == id))

    cars_one = query.first()

    cars_one = (
        (cars_one.to_dict() if hasattr(cars_one, "to_dict") else vars(cars_one))
        if cars_one
        else cars_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cars_one": cars_one},
    }
    return res


async def post_cars(
    request: Request,
    db: Session,
    raw_data: schemas.PostCars,
):
    name: str = raw_data.name
    tier: str = raw_data.tier
    unlock_level: Union[int, float] = raw_data.unlock_level
    base_speed: Union[int, float] = raw_data.base_speed
    base_acceleration: Union[int, float] = raw_data.base_acceleration
    base_handling: Union[int, float] = raw_data.base_handling
    base_nitro: Union[int, float] = raw_data.base_nitro
    thumbnail_asset: str = raw_data.thumbnail_asset
    model_asset: str = raw_data.model_asset
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "name": name,
        "tier": tier,
        "base_nitro": base_nitro,
        "base_speed": base_speed,
        "sort_order": sort_order,
        "model_asset": model_asset,
        "unlock_level": unlock_level,
        "base_handling": base_handling,
        "thumbnail_asset": thumbnail_asset,
        "base_acceleration": base_acceleration,
    }
    new_cars = models.Cars(**record_to_be_added)
    db.add(new_cars)
    db.commit()
    db.refresh(new_cars)
    cars_inserted_record = new_cars.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cars_inserted_record": cars_inserted_record},
    }
    return res


async def put_cars_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCarsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    tier: str = raw_data.tier
    unlock_level: Union[int, float] = raw_data.unlock_level
    base_speed: Union[int, float] = raw_data.base_speed
    base_acceleration: Union[int, float] = raw_data.base_acceleration
    base_handling: Union[int, float] = raw_data.base_handling
    base_nitro: Union[int, float] = raw_data.base_nitro
    thumbnail_asset: str = raw_data.thumbnail_asset
    model_asset: str = raw_data.model_asset
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.Cars)
    query = query.filter(and_(models.Cars.id == id))
    cars_edited_record = query.first()

    if cars_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "tier": tier,
            "base_nitro": base_nitro,
            "base_speed": base_speed,
            "sort_order": sort_order,
            "model_asset": model_asset,
            "unlock_level": unlock_level,
            "base_handling": base_handling,
            "thumbnail_asset": thumbnail_asset,
            "base_acceleration": base_acceleration,
        }.items():
            setattr(cars_edited_record, key, value)

        db.commit()

        db.refresh(cars_edited_record)

        cars_edited_record = (
            cars_edited_record.to_dict()
            if hasattr(cars_edited_record, "to_dict")
            else vars(cars_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cars_edited_record": cars_edited_record},
    }
    return res


async def get_player_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerProfiles)

    player_profiles_all = query.all()
    player_profiles_all = (
        [new_data.to_dict() for new_data in player_profiles_all]
        if player_profiles_all
        else player_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_profiles_all": player_profiles_all},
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


async def get_player_cars(
    request: Request,
    db: Session,
):

    query = db.query(models.PlayerCars)

    player_cars_all = query.all()
    player_cars_all = (
        [new_data.to_dict() for new_data in player_cars_all]
        if player_cars_all
        else player_cars_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_cars_all": player_cars_all},
    }
    return res


async def get_player_cars_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerCars)
    query = query.filter(and_(models.PlayerCars.id == id))

    player_cars_one = query.first()

    player_cars_one = (
        (
            player_cars_one.to_dict()
            if hasattr(player_cars_one, "to_dict")
            else vars(player_cars_one)
        )
        if player_cars_one
        else player_cars_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_cars_one": player_cars_one},
    }
    return res


async def post_achievements(
    request: Request,
    db: Session,
    raw_data: schemas.PostAchievements,
):
    code: str = raw_data.code
    name: str = raw_data.name
    description: str = raw_data.description
    icon_asset: str = raw_data.icon_asset
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "code": code,
        "name": name,
        "icon_asset": icon_asset,
        "sort_order": sort_order,
        "description": description,
    }
    new_achievements = models.Achievements(**record_to_be_added)
    db.add(new_achievements)
    db.commit()
    db.refresh(new_achievements)
    achievements_inserted_record = new_achievements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_inserted_record": achievements_inserted_record},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICIxMjM0cmlzaGF2cmFqMjAwOEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI4OThiMTMyNmEyNTI0YTNkYWIyYTY1ZjU4MmJiNzdmNiIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJSaXNoYXZSYWoiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODE2MTQxODgsICJleHBpcnlfdGltZSI6IDE3ODE2MTQxODh9FRF7fQmAo3FzLU1zSiBpAS8oxvfSGvWoJcyeKsGisNNL_TJuXjeIuovfTr4NTDWms8y-adFdL_ATFWQ32Kz_AA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_194f396c1e75476cb4ba366d7bf56852",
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


async def get_xp_events(
    request: Request,
    db: Session,
):

    query = db.query(models.XpEvents)

    xp_events_all = query.all()
    xp_events_all = (
        [new_data.to_dict() for new_data in xp_events_all]
        if xp_events_all
        else xp_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"xp_events_all": xp_events_all},
    }
    return res


async def get_xp_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.XpEvents)
    query = query.filter(and_(models.XpEvents.id == id))

    xp_events_one = query.first()

    xp_events_one = (
        (
            xp_events_one.to_dict()
            if hasattr(xp_events_one, "to_dict")
            else vars(xp_events_one)
        )
        if xp_events_one
        else xp_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"xp_events_one": xp_events_one},
    }
    return res


async def get_player_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerProfiles)
    query = query.filter(and_(models.PlayerProfiles.id == id))

    player_profiles_one = query.first()

    player_profiles_one = (
        (
            player_profiles_one.to_dict()
            if hasattr(player_profiles_one, "to_dict")
            else vars(player_profiles_one)
        )
        if player_profiles_one
        else player_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_profiles_one": player_profiles_one},
    }
    return res


async def post_player_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    player_level: Union[int, float] = raw_data.player_level
    current_xp: Union[int, float] = raw_data.current_xp
    total_coins: Union[int, float] = raw_data.total_coins
    selected_car_id: Union[int, float] = raw_data.selected_car_id
    total_races: Union[int, float] = raw_data.total_races
    total_score: Union[int, float] = raw_data.total_score
    rank_title: str = raw_data.rank_title
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "current_xp": current_xp,
        "rank_title": rank_title,
        "total_coins": total_coins,
        "total_races": total_races,
        "total_score": total_score,
        "display_name": display_name,
        "player_level": player_level,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "selected_car_id": selected_car_id,
    }
    new_player_profiles = models.PlayerProfiles(**record_to_be_added)
    db.add(new_player_profiles)
    db.commit()
    db.refresh(new_player_profiles)
    player_profiles_inserted_record = new_player_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_profiles_inserted_record": player_profiles_inserted_record},
    }
    return res


async def put_player_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    player_level: Union[int, float] = raw_data.player_level
    current_xp: Union[int, float] = raw_data.current_xp
    total_coins: Union[int, float] = raw_data.total_coins
    selected_car_id: Union[int, float] = raw_data.selected_car_id
    total_races: Union[int, float] = raw_data.total_races
    total_score: Union[int, float] = raw_data.total_score
    rank_title: str = raw_data.rank_title
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PlayerProfiles)
    query = query.filter(and_(models.PlayerProfiles.id == id))
    player_profiles_edited_record = query.first()

    if player_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "current_xp": current_xp,
            "rank_title": rank_title,
            "total_coins": total_coins,
            "total_races": total_races,
            "total_score": total_score,
            "display_name": display_name,
            "player_level": player_level,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "selected_car_id": selected_car_id,
        }.items():
            setattr(player_profiles_edited_record, key, value)

        db.commit()

        db.refresh(player_profiles_edited_record)

        player_profiles_edited_record = (
            player_profiles_edited_record.to_dict()
            if hasattr(player_profiles_edited_record, "to_dict")
            else vars(player_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_profiles_edited_record": player_profiles_edited_record},
    }
    return res


async def delete_player_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerProfiles)
    query = query.filter(and_(models.PlayerProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_profiles_deleted = record_to_delete.to_dict()
    else:
        player_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_profiles_deleted": player_profiles_deleted},
    }
    return res


async def delete_level_thresholds_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.LevelThresholds)
    query = query.filter(and_(models.LevelThresholds.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        level_thresholds_deleted = record_to_delete.to_dict()
    else:
        level_thresholds_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"level_thresholds_deleted": level_thresholds_deleted},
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
            """yiCnkkgmd1cQfmJzWTVyOc78bmZNercQMw1xnPlg9kE=""",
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


async def get_personal_bests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PersonalBests)
    query = query.filter(and_(models.PersonalBests.id == id))

    personal_bests_one = query.first()

    personal_bests_one = (
        (
            personal_bests_one.to_dict()
            if hasattr(personal_bests_one, "to_dict")
            else vars(personal_bests_one)
        )
        if personal_bests_one
        else personal_bests_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"personal_bests_one": personal_bests_one},
    }
    return res


async def post_personal_bests(
    request: Request,
    db: Session,
    raw_data: schemas.PostPersonalBests,
):
    player_id: Union[int, float] = raw_data.player_id
    track_id: Union[int, float] = raw_data.track_id
    difficulty: str = raw_data.difficulty
    best_score: Union[int, float] = raw_data.best_score
    races_played: Union[int, float] = raw_data.races_played
    last_score: Union[int, float] = raw_data.last_score
    last_raced_at_dt: str = convert_to_datetime(raw_data.last_raced_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "track_id": track_id,
        "player_id": player_id,
        "best_score": best_score,
        "difficulty": difficulty,
        "last_score": last_score,
        "races_played": races_played,
        "updated_at_dt": updated_at_dt,
        "last_raced_at_dt": last_raced_at_dt,
    }
    new_personal_bests = models.PersonalBests(**record_to_be_added)
    db.add(new_personal_bests)
    db.commit()
    db.refresh(new_personal_bests)
    personal_bests_inserted_record = new_personal_bests.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"personal_bests_inserted_record": personal_bests_inserted_record},
    }
    return res


async def put_personal_bests_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPersonalBestsId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    track_id: Union[int, float] = raw_data.track_id
    difficulty: str = raw_data.difficulty
    best_score: Union[int, float] = raw_data.best_score
    races_played: Union[int, float] = raw_data.races_played
    last_score: Union[int, float] = raw_data.last_score
    last_raced_at_dt: str = convert_to_datetime(raw_data.last_raced_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PersonalBests)
    query = query.filter(and_(models.PersonalBests.id == id))
    personal_bests_edited_record = query.first()

    if personal_bests_edited_record:
        for key, value in {
            "id": id,
            "track_id": track_id,
            "player_id": player_id,
            "best_score": best_score,
            "difficulty": difficulty,
            "last_score": last_score,
            "races_played": races_played,
            "updated_at_dt": updated_at_dt,
            "last_raced_at_dt": last_raced_at_dt,
        }.items():
            setattr(personal_bests_edited_record, key, value)

        db.commit()

        db.refresh(personal_bests_edited_record)

        personal_bests_edited_record = (
            personal_bests_edited_record.to_dict()
            if hasattr(personal_bests_edited_record, "to_dict")
            else vars(personal_bests_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"personal_bests_edited_record": personal_bests_edited_record},
    }
    return res


async def delete_personal_bests_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PersonalBests)
    query = query.filter(and_(models.PersonalBests.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        personal_bests_deleted = record_to_delete.to_dict()
    else:
        personal_bests_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"personal_bests_deleted": personal_bests_deleted},
    }
    return res


async def get_player_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerAchievements)
    query = query.filter(and_(models.PlayerAchievements.id == id))

    player_achievements_one = query.first()

    player_achievements_one = (
        (
            player_achievements_one.to_dict()
            if hasattr(player_achievements_one, "to_dict")
            else vars(player_achievements_one)
        )
        if player_achievements_one
        else player_achievements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_achievements_one": player_achievements_one},
    }
    return res


async def post_player_achievements(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerAchievements,
):
    player_id: Union[int, float] = raw_data.player_id
    achievement_id: Union[int, float] = raw_data.achievement_id
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    record_to_be_added = {
        "player_id": player_id,
        "achievement_id": achievement_id,
        "unlocked_at_dt": unlocked_at_dt,
    }
    new_player_achievements = models.PlayerAchievements(**record_to_be_added)
    db.add(new_player_achievements)
    db.commit()
    db.refresh(new_player_achievements)
    player_achievements_inserted_record = new_player_achievements.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_achievements_inserted_record": player_achievements_inserted_record
        },
    }
    return res


async def put_player_achievements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerAchievementsId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    achievement_id: Union[int, float] = raw_data.achievement_id
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)

    query = db.query(models.PlayerAchievements)
    query = query.filter(and_(models.PlayerAchievements.id == id))
    player_achievements_edited_record = query.first()

    if player_achievements_edited_record:
        for key, value in {
            "id": id,
            "player_id": player_id,
            "achievement_id": achievement_id,
            "unlocked_at_dt": unlocked_at_dt,
        }.items():
            setattr(player_achievements_edited_record, key, value)

        db.commit()

        db.refresh(player_achievements_edited_record)

        player_achievements_edited_record = (
            player_achievements_edited_record.to_dict()
            if hasattr(player_achievements_edited_record, "to_dict")
            else vars(player_achievements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "player_achievements_edited_record": player_achievements_edited_record
        },
    }
    return res


async def delete_player_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerAchievements)
    query = query.filter(and_(models.PlayerAchievements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_achievements_deleted = record_to_delete.to_dict()
    else:
        player_achievements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_achievements_deleted": player_achievements_deleted},
    }
    return res


async def post_player_cars(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlayerCars,
):
    player_id: Union[int, float] = raw_data.player_id
    car_id: Union[int, float] = raw_data.car_id
    is_unlocked: Union[int, float] = raw_data.is_unlocked
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)
    paint_color: str = raw_data.paint_color
    livery_pattern: str = raw_data.livery_pattern
    paint_finish: str = raw_data.paint_finish
    body_kit: str = raw_data.body_kit
    wheel_design: str = raw_data.wheel_design
    wheel_finish: str = raw_data.wheel_finish
    engine_level: Union[int, float] = raw_data.engine_level
    tires_level: Union[int, float] = raw_data.tires_level
    nitro_level: Union[int, float] = raw_data.nitro_level
    suspension_level: Union[int, float] = raw_data.suspension_level
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "car_id": car_id,
        "body_kit": body_kit,
        "player_id": player_id,
        "is_unlocked": is_unlocked,
        "nitro_level": nitro_level,
        "paint_color": paint_color,
        "tires_level": tires_level,
        "engine_level": engine_level,
        "paint_finish": paint_finish,
        "wheel_design": wheel_design,
        "wheel_finish": wheel_finish,
        "updated_at_dt": updated_at_dt,
        "livery_pattern": livery_pattern,
        "unlocked_at_dt": unlocked_at_dt,
        "suspension_level": suspension_level,
    }
    new_player_cars = models.PlayerCars(**record_to_be_added)
    db.add(new_player_cars)
    db.commit()
    db.refresh(new_player_cars)
    player_cars_inserted_record = new_player_cars.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_cars_inserted_record": player_cars_inserted_record},
    }
    return res


async def put_player_cars_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPlayerCarsId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    car_id: Union[int, float] = raw_data.car_id
    is_unlocked: Union[int, float] = raw_data.is_unlocked
    unlocked_at_dt: str = convert_to_datetime(raw_data.unlocked_at_dt)
    paint_color: str = raw_data.paint_color
    livery_pattern: str = raw_data.livery_pattern
    paint_finish: str = raw_data.paint_finish
    body_kit: str = raw_data.body_kit
    wheel_design: str = raw_data.wheel_design
    wheel_finish: str = raw_data.wheel_finish
    engine_level: Union[int, float] = raw_data.engine_level
    tires_level: Union[int, float] = raw_data.tires_level
    nitro_level: Union[int, float] = raw_data.nitro_level
    suspension_level: Union[int, float] = raw_data.suspension_level
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PlayerCars)
    query = query.filter(and_(models.PlayerCars.id == id))
    player_cars_edited_record = query.first()

    if player_cars_edited_record:
        for key, value in {
            "id": id,
            "car_id": car_id,
            "body_kit": body_kit,
            "player_id": player_id,
            "is_unlocked": is_unlocked,
            "nitro_level": nitro_level,
            "paint_color": paint_color,
            "tires_level": tires_level,
            "engine_level": engine_level,
            "paint_finish": paint_finish,
            "wheel_design": wheel_design,
            "wheel_finish": wheel_finish,
            "updated_at_dt": updated_at_dt,
            "livery_pattern": livery_pattern,
            "unlocked_at_dt": unlocked_at_dt,
            "suspension_level": suspension_level,
        }.items():
            setattr(player_cars_edited_record, key, value)

        db.commit()

        db.refresh(player_cars_edited_record)

        player_cars_edited_record = (
            player_cars_edited_record.to_dict()
            if hasattr(player_cars_edited_record, "to_dict")
            else vars(player_cars_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_cars_edited_record": player_cars_edited_record},
    }
    return res


async def get_achievements(
    request: Request,
    db: Session,
):

    query = db.query(models.Achievements)

    achievements_all = query.all()
    achievements_all = (
        [new_data.to_dict() for new_data in achievements_all]
        if achievements_all
        else achievements_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_all": achievements_all},
    }
    return res


async def get_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    achievements_one = query.first()

    achievements_one = (
        (
            achievements_one.to_dict()
            if hasattr(achievements_one, "to_dict")
            else vars(achievements_one)
        )
        if achievements_one
        else achievements_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_one": achievements_one},
    }
    return res


async def get_tracks(
    request: Request,
    db: Session,
):

    query = db.query(models.Tracks)

    tracks_all = query.all()
    tracks_all = (
        [new_data.to_dict() for new_data in tracks_all] if tracks_all else tracks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tracks_all": tracks_all},
    }
    return res


async def delete_player_cars_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PlayerCars)
    query = query.filter(and_(models.PlayerCars.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        player_cars_deleted = record_to_delete.to_dict()
    else:
        player_cars_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"player_cars_deleted": player_cars_deleted},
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

    secret_key = """yiCnkkgmd1cQfmJzWTVyOc78bmZNercQMw1xnPlg9kE="""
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


async def put_achievements_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAchievementsId,
):
    id: str = raw_data.id
    code: str = raw_data.code
    name: str = raw_data.name
    description: str = raw_data.description
    icon_asset: str = raw_data.icon_asset
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))
    achievements_edited_record = query.first()

    if achievements_edited_record:
        for key, value in {
            "id": id,
            "code": code,
            "name": name,
            "icon_asset": icon_asset,
            "sort_order": sort_order,
            "description": description,
        }.items():
            setattr(achievements_edited_record, key, value)

        db.commit()

        db.refresh(achievements_edited_record)

        achievements_edited_record = (
            achievements_edited_record.to_dict()
            if hasattr(achievements_edited_record, "to_dict")
            else vars(achievements_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_edited_record": achievements_edited_record},
    }
    return res


async def delete_achievements_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Achievements)
    query = query.filter(and_(models.Achievements.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        achievements_deleted = record_to_delete.to_dict()
    else:
        achievements_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"achievements_deleted": achievements_deleted},
    }
    return res


async def post_race_scores(
    request: Request,
    db: Session,
    raw_data: schemas.PostRaceScores,
):
    player_id: Union[int, float] = raw_data.player_id
    car_id: Union[int, float] = raw_data.car_id
    track_id: Union[int, float] = raw_data.track_id
    difficulty: str = raw_data.difficulty
    score: Union[int, float] = raw_data.score
    base_score: Union[int, float] = raw_data.base_score
    combo_bonus: Union[int, float] = raw_data.combo_bonus
    checkpoint_bonus: Union[int, float] = raw_data.checkpoint_bonus
    nitro_bonus: Union[int, float] = raw_data.nitro_bonus
    max_combo_multiplier: Union[int, float] = raw_data.max_combo_multiplier
    xp_earned: Union[int, float] = raw_data.xp_earned
    coins_earned: Union[int, float] = raw_data.coins_earned
    is_personal_best: Union[int, float] = raw_data.is_personal_best
    race_duration_seconds: Union[int, float] = raw_data.race_duration_seconds
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "score": score,
        "car_id": car_id,
        "track_id": track_id,
        "player_id": player_id,
        "xp_earned": xp_earned,
        "base_score": base_score,
        "difficulty": difficulty,
        "combo_bonus": combo_bonus,
        "nitro_bonus": nitro_bonus,
        "coins_earned": coins_earned,
        "created_at_dt": created_at_dt,
        "checkpoint_bonus": checkpoint_bonus,
        "is_personal_best": is_personal_best,
        "max_combo_multiplier": max_combo_multiplier,
        "race_duration_seconds": race_duration_seconds,
    }
    new_race_scores = models.RaceScores(**record_to_be_added)
    db.add(new_race_scores)
    db.commit()
    db.refresh(new_race_scores)
    race_scores_inserted_record = new_race_scores.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"race_scores_inserted_record": race_scores_inserted_record},
    }
    return res


async def put_race_scores_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutRaceScoresId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    car_id: Union[int, float] = raw_data.car_id
    track_id: Union[int, float] = raw_data.track_id
    difficulty: str = raw_data.difficulty
    score: Union[int, float] = raw_data.score
    base_score: Union[int, float] = raw_data.base_score
    combo_bonus: Union[int, float] = raw_data.combo_bonus
    checkpoint_bonus: Union[int, float] = raw_data.checkpoint_bonus
    nitro_bonus: Union[int, float] = raw_data.nitro_bonus
    max_combo_multiplier: Union[int, float] = raw_data.max_combo_multiplier
    xp_earned: Union[int, float] = raw_data.xp_earned
    coins_earned: Union[int, float] = raw_data.coins_earned
    is_personal_best: Union[int, float] = raw_data.is_personal_best
    race_duration_seconds: Union[int, float] = raw_data.race_duration_seconds
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.RaceScores)
    query = query.filter(and_(models.RaceScores.id == id))
    race_scores_edited_record = query.first()

    if race_scores_edited_record:
        for key, value in {
            "id": id,
            "score": score,
            "car_id": car_id,
            "track_id": track_id,
            "player_id": player_id,
            "xp_earned": xp_earned,
            "base_score": base_score,
            "difficulty": difficulty,
            "combo_bonus": combo_bonus,
            "nitro_bonus": nitro_bonus,
            "coins_earned": coins_earned,
            "created_at_dt": created_at_dt,
            "checkpoint_bonus": checkpoint_bonus,
            "is_personal_best": is_personal_best,
            "max_combo_multiplier": max_combo_multiplier,
            "race_duration_seconds": race_duration_seconds,
        }.items():
            setattr(race_scores_edited_record, key, value)

        db.commit()

        db.refresh(race_scores_edited_record)

        race_scores_edited_record = (
            race_scores_edited_record.to_dict()
            if hasattr(race_scores_edited_record, "to_dict")
            else vars(race_scores_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"race_scores_edited_record": race_scores_edited_record},
    }
    return res


async def delete_race_scores_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.RaceScores)
    query = query.filter(and_(models.RaceScores.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        race_scores_deleted = record_to_delete.to_dict()
    else:
        race_scores_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"race_scores_deleted": race_scores_deleted},
    }
    return res


async def delete_cars_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Cars)
    query = query.filter(and_(models.Cars.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        cars_deleted = record_to_delete.to_dict()
    else:
        cars_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"cars_deleted": cars_deleted},
    }
    return res


async def post_xp_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostXpEvents,
):
    player_id: Union[int, float] = raw_data.player_id
    source_type: str = raw_data.source_type
    source_id: Union[int, float] = raw_data.source_id
    xp_amount: Union[int, float] = raw_data.xp_amount
    level_before: Union[int, float] = raw_data.level_before
    level_after: Union[int, float] = raw_data.level_after
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "player_id": player_id,
        "source_id": source_id,
        "xp_amount": xp_amount,
        "level_after": level_after,
        "source_type": source_type,
        "level_before": level_before,
        "created_at_dt": created_at_dt,
    }
    new_xp_events = models.XpEvents(**record_to_be_added)
    db.add(new_xp_events)
    db.commit()
    db.refresh(new_xp_events)
    xp_events_inserted_record = new_xp_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"xp_events_inserted_record": xp_events_inserted_record},
    }
    return res


async def put_xp_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutXpEventsId,
):
    id: str = raw_data.id
    player_id: Union[int, float] = raw_data.player_id
    source_type: str = raw_data.source_type
    source_id: Union[int, float] = raw_data.source_id
    xp_amount: Union[int, float] = raw_data.xp_amount
    level_before: Union[int, float] = raw_data.level_before
    level_after: Union[int, float] = raw_data.level_after
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.XpEvents)
    query = query.filter(and_(models.XpEvents.id == id))
    xp_events_edited_record = query.first()

    if xp_events_edited_record:
        for key, value in {
            "id": id,
            "player_id": player_id,
            "source_id": source_id,
            "xp_amount": xp_amount,
            "level_after": level_after,
            "source_type": source_type,
            "level_before": level_before,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(xp_events_edited_record, key, value)

        db.commit()

        db.refresh(xp_events_edited_record)

        xp_events_edited_record = (
            xp_events_edited_record.to_dict()
            if hasattr(xp_events_edited_record, "to_dict")
            else vars(xp_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"xp_events_edited_record": xp_events_edited_record},
    }
    return res


async def delete_xp_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.XpEvents)
    query = query.filter(and_(models.XpEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        xp_events_deleted = record_to_delete.to_dict()
    else:
        xp_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"xp_events_deleted": xp_events_deleted},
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

    secret_key = """yiCnkkgmd1cQfmJzWTVyOc78bmZNercQMw1xnPlg9kE="""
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


async def get_tracks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tracks)
    query = query.filter(and_(models.Tracks.id == id))

    tracks_one = query.first()

    tracks_one = (
        (tracks_one.to_dict() if hasattr(tracks_one, "to_dict") else vars(tracks_one))
        if tracks_one
        else tracks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tracks_one": tracks_one},
    }
    return res


async def post_tracks(
    request: Request,
    db: Session,
    raw_data: schemas.PostTracks,
):
    name: str = raw_data.name
    environment: str = raw_data.environment
    description: str = raw_data.description
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "name": name,
        "sort_order": sort_order,
        "description": description,
        "environment": environment,
    }
    new_tracks = models.Tracks(**record_to_be_added)
    db.add(new_tracks)
    db.commit()
    db.refresh(new_tracks)
    tracks_inserted_record = new_tracks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tracks_inserted_record": tracks_inserted_record},
    }
    return res


async def put_tracks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTracksId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    environment: str = raw_data.environment
    description: str = raw_data.description
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.Tracks)
    query = query.filter(and_(models.Tracks.id == id))
    tracks_edited_record = query.first()

    if tracks_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "sort_order": sort_order,
            "description": description,
            "environment": environment,
        }.items():
            setattr(tracks_edited_record, key, value)

        db.commit()

        db.refresh(tracks_edited_record)

        tracks_edited_record = (
            tracks_edited_record.to_dict()
            if hasattr(tracks_edited_record, "to_dict")
            else vars(tracks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tracks_edited_record": tracks_edited_record},
    }
    return res


async def delete_tracks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Tracks)
    query = query.filter(and_(models.Tracks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tracks_deleted = record_to_delete.to_dict()
    else:
        tracks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tracks_deleted": tracks_deleted},
    }
    return res
