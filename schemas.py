from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class Achievements(BaseModel):
    code: str
    name: str
    description: str
    icon_asset: Optional[str]=None
    sort_order: int


class ReadAchievements(BaseModel):
    code: str
    name: str
    description: str
    icon_asset: Optional[str]=None
    sort_order: int
    class Config:
        from_attributes = True


class Cars(BaseModel):
    name: str
    tier: str
    unlock_level: int
    base_speed: int
    base_acceleration: int
    base_handling: int
    base_nitro: int
    thumbnail_asset: Optional[str]=None
    model_asset: Optional[str]=None
    sort_order: int


class ReadCars(BaseModel):
    name: str
    tier: str
    unlock_level: int
    base_speed: int
    base_acceleration: int
    base_handling: int
    base_nitro: int
    thumbnail_asset: Optional[str]=None
    model_asset: Optional[str]=None
    sort_order: int
    class Config:
        from_attributes = True


class LevelThresholds(BaseModel):
    level: int
    xp_required: int
    cumulative_xp: int
    coin_reward: int
    unlocks_car_id: Optional[Union[int, float]]=None
    badge_title: Optional[str]=None


class ReadLevelThresholds(BaseModel):
    level: int
    xp_required: int
    cumulative_xp: int
    coin_reward: int
    unlocks_car_id: Optional[Union[int, float]]=None
    badge_title: Optional[str]=None
    class Config:
        from_attributes = True


class PersonalBests(BaseModel):
    player_id: int
    track_id: int
    difficulty: str
    best_score: int
    races_played: int
    last_score: int
    last_raced_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPersonalBests(BaseModel):
    player_id: int
    track_id: int
    difficulty: str
    best_score: int
    races_played: int
    last_score: int
    last_raced_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerAchievements(BaseModel):
    player_id: int
    achievement_id: int
    unlocked_at_dt: Optional[Any]=None


class ReadPlayerAchievements(BaseModel):
    player_id: int
    achievement_id: int
    unlocked_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerCars(BaseModel):
    player_id: int
    car_id: int
    is_unlocked: int
    unlocked_at_dt: Optional[Any]=None
    paint_color: str
    livery_pattern: str
    paint_finish: str
    body_kit: str
    wheel_design: str
    wheel_finish: str
    engine_level: int
    tires_level: int
    nitro_level: int
    suspension_level: int
    updated_at_dt: Optional[Any]=None


class ReadPlayerCars(BaseModel):
    player_id: int
    car_id: int
    is_unlocked: int
    unlocked_at_dt: Optional[Any]=None
    paint_color: str
    livery_pattern: str
    paint_finish: str
    body_kit: str
    wheel_design: str
    wheel_finish: str
    engine_level: int
    tires_level: int
    nitro_level: int
    suspension_level: int
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PlayerProfiles(BaseModel):
    user_id: int
    display_name: str
    player_level: int
    current_xp: int
    total_coins: int
    selected_car_id: int
    total_races: int
    total_score: int
    rank_title: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPlayerProfiles(BaseModel):
    user_id: int
    display_name: str
    player_level: int
    current_xp: int
    total_coins: int
    selected_car_id: int
    total_races: int
    total_score: int
    rank_title: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class RaceScores(BaseModel):
    player_id: int
    car_id: int
    track_id: int
    difficulty: str
    score: int
    base_score: int
    combo_bonus: int
    checkpoint_bonus: int
    nitro_bonus: int
    max_combo_multiplier: int
    xp_earned: int
    coins_earned: int
    is_personal_best: int
    race_duration_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadRaceScores(BaseModel):
    player_id: int
    car_id: int
    track_id: int
    difficulty: str
    score: int
    base_score: int
    combo_bonus: int
    checkpoint_bonus: int
    nitro_bonus: int
    max_combo_multiplier: int
    xp_earned: int
    coins_earned: int
    is_personal_best: int
    race_duration_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Tracks(BaseModel):
    name: str
    environment: str
    description: Optional[str]=None
    sort_order: int


class ReadTracks(BaseModel):
    name: str
    environment: str
    description: Optional[str]=None
    sort_order: int
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class XpEvents(BaseModel):
    player_id: int
    source_type: str
    source_id: Optional[Union[int, float]]=None
    xp_amount: int
    level_before: int
    level_after: int
    created_at_dt: Optional[Any]=None


class ReadXpEvents(BaseModel):
    player_id: int
    source_type: str
    source_id: Optional[Union[int, float]]=None
    xp_amount: int
    level_before: int
    level_after: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PutLevelThresholdsId(BaseModel):
    id: str = Field(..., max_length=100)
    level: Union[int, float] = Field(...)
    xp_required: Union[int, float] = Field(...)
    cumulative_xp: Union[int, float] = Field(...)
    coin_reward: Union[int, float] = Field(...)
    unlocks_car_id: Optional[Union[int, float]]=None
    badge_title: Optional[str]=None

    class Config:
        from_attributes = True



class PostLevelThresholds(BaseModel):
    level: Union[int, float] = Field(...)
    xp_required: Union[int, float] = Field(...)
    cumulative_xp: Union[int, float] = Field(...)
    coin_reward: Union[int, float] = Field(...)
    unlocks_car_id: Optional[Union[int, float]]=None
    badge_title: Optional[str]=None

    class Config:
        from_attributes = True



class PostCars(BaseModel):
    name: str = Field(..., max_length=100)
    tier: str = Field(..., max_length=20)
    unlock_level: Union[int, float] = Field(...)
    base_speed: Union[int, float] = Field(...)
    base_acceleration: Union[int, float] = Field(...)
    base_handling: Union[int, float] = Field(...)
    base_nitro: Union[int, float] = Field(...)
    thumbnail_asset: Optional[str]=None
    model_asset: Optional[str]=None
    sort_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutCarsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    tier: str = Field(..., max_length=20)
    unlock_level: Union[int, float] = Field(...)
    base_speed: Union[int, float] = Field(...)
    base_acceleration: Union[int, float] = Field(...)
    base_handling: Union[int, float] = Field(...)
    base_nitro: Union[int, float] = Field(...)
    thumbnail_asset: Optional[str]=None
    model_asset: Optional[str]=None
    sort_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostAchievements(BaseModel):
    code: str = Field(..., max_length=50)
    name: str = Field(..., max_length=100)
    description: str = Field(..., max_length=100)
    icon_asset: Optional[str]=None
    sort_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostPlayerProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=50)
    player_level: Union[int, float] = Field(...)
    current_xp: Union[int, float] = Field(...)
    total_coins: Union[int, float] = Field(...)
    selected_car_id: Union[int, float] = Field(...)
    total_races: Union[int, float] = Field(...)
    total_score: Union[int, float] = Field(...)
    rank_title: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: str = Field(..., max_length=50)
    player_level: Union[int, float] = Field(...)
    current_xp: Union[int, float] = Field(...)
    total_coins: Union[int, float] = Field(...)
    selected_car_id: Union[int, float] = Field(...)
    total_races: Union[int, float] = Field(...)
    total_score: Union[int, float] = Field(...)
    rank_title: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPersonalBests(BaseModel):
    player_id: Union[int, float] = Field(...)
    track_id: Union[int, float] = Field(...)
    difficulty: str = Field(..., max_length=20)
    best_score: Union[int, float] = Field(...)
    races_played: Union[int, float] = Field(...)
    last_score: Union[int, float] = Field(...)
    last_raced_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPersonalBestsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    track_id: Union[int, float] = Field(...)
    difficulty: str = Field(..., max_length=20)
    best_score: Union[int, float] = Field(...)
    races_played: Union[int, float] = Field(...)
    last_score: Union[int, float] = Field(...)
    last_raced_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerAchievements(BaseModel):
    player_id: Union[int, float] = Field(...)
    achievement_id: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerAchievementsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    achievement_id: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlayerCars(BaseModel):
    player_id: Union[int, float] = Field(...)
    car_id: Union[int, float] = Field(...)
    is_unlocked: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None
    paint_color: str = Field(..., max_length=20)
    livery_pattern: str = Field(..., max_length=50)
    paint_finish: str = Field(..., max_length=20)
    body_kit: str = Field(..., max_length=20)
    wheel_design: str = Field(..., max_length=30)
    wheel_finish: str = Field(..., max_length=20)
    engine_level: Union[int, float] = Field(...)
    tires_level: Union[int, float] = Field(...)
    nitro_level: Union[int, float] = Field(...)
    suspension_level: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPlayerCarsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    car_id: Union[int, float] = Field(...)
    is_unlocked: Union[int, float] = Field(...)
    unlocked_at_dt: Optional[str]=None
    paint_color: str = Field(..., max_length=20)
    livery_pattern: str = Field(..., max_length=50)
    paint_finish: str = Field(..., max_length=20)
    body_kit: str = Field(..., max_length=20)
    wheel_design: str = Field(..., max_length=30)
    wheel_finish: str = Field(..., max_length=20)
    engine_level: Union[int, float] = Field(...)
    tires_level: Union[int, float] = Field(...)
    nitro_level: Union[int, float] = Field(...)
    suspension_level: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAchievementsId(BaseModel):
    id: str = Field(..., max_length=100)
    code: str = Field(..., max_length=50)
    name: str = Field(..., max_length=100)
    description: str = Field(..., max_length=100)
    icon_asset: Optional[str]=None
    sort_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PostRaceScores(BaseModel):
    player_id: Union[int, float] = Field(...)
    car_id: Union[int, float] = Field(...)
    track_id: Union[int, float] = Field(...)
    difficulty: str = Field(..., max_length=20)
    score: Union[int, float] = Field(...)
    base_score: Union[int, float] = Field(...)
    combo_bonus: Union[int, float] = Field(...)
    checkpoint_bonus: Union[int, float] = Field(...)
    nitro_bonus: Union[int, float] = Field(...)
    max_combo_multiplier: Union[int, float] = Field(...)
    xp_earned: Union[int, float] = Field(...)
    coins_earned: Union[int, float] = Field(...)
    is_personal_best: Union[int, float] = Field(...)
    race_duration_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutRaceScoresId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    car_id: Union[int, float] = Field(...)
    track_id: Union[int, float] = Field(...)
    difficulty: str = Field(..., max_length=20)
    score: Union[int, float] = Field(...)
    base_score: Union[int, float] = Field(...)
    combo_bonus: Union[int, float] = Field(...)
    checkpoint_bonus: Union[int, float] = Field(...)
    nitro_bonus: Union[int, float] = Field(...)
    max_combo_multiplier: Union[int, float] = Field(...)
    xp_earned: Union[int, float] = Field(...)
    coins_earned: Union[int, float] = Field(...)
    is_personal_best: Union[int, float] = Field(...)
    race_duration_seconds: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostXpEvents(BaseModel):
    player_id: Union[int, float] = Field(...)
    source_type: str = Field(..., max_length=30)
    source_id: Optional[Union[int, float]]=None
    xp_amount: Union[int, float] = Field(...)
    level_before: Union[int, float] = Field(...)
    level_after: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutXpEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    player_id: Union[int, float] = Field(...)
    source_type: str = Field(..., max_length=30)
    source_id: Optional[Union[int, float]]=None
    xp_amount: Union[int, float] = Field(...)
    level_before: Union[int, float] = Field(...)
    level_after: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTracks(BaseModel):
    name: str = Field(..., max_length=100)
    environment: str = Field(..., max_length=50)
    description: Optional[str]=None
    sort_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



class PutTracksId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    environment: str = Field(..., max_length=50)
    description: Optional[str]=None
    sort_order: Union[int, float] = Field(...)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetLevelThresholdsIdQueryParams(BaseModel):
    """Query parameter validation for get_level_thresholds_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetRaceScoresIdQueryParams(BaseModel):
    """Query parameter validation for get_race_scores_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCarsIdQueryParams(BaseModel):
    """Query parameter validation for get_cars_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerCarsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_cars_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetXpEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_xp_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_player_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteLevelThresholdsIdQueryParams(BaseModel):
    """Query parameter validation for delete_level_thresholds_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPersonalBestsIdQueryParams(BaseModel):
    """Query parameter validation for get_personal_bests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePersonalBestsIdQueryParams(BaseModel):
    """Query parameter validation for delete_personal_bests_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPlayerAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for get_player_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for get_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePlayerCarsIdQueryParams(BaseModel):
    """Query parameter validation for delete_player_cars_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAchievementsIdQueryParams(BaseModel):
    """Query parameter validation for delete_achievements_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteRaceScoresIdQueryParams(BaseModel):
    """Query parameter validation for delete_race_scores_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCarsIdQueryParams(BaseModel):
    """Query parameter validation for delete_cars_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteXpEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_xp_events_id"""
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


class GetTracksIdQueryParams(BaseModel):
    """Query parameter validation for get_tracks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTracksIdQueryParams(BaseModel):
    """Query parameter validation for delete_tracks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
