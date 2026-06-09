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




class Achievements(Base):
    __tablename__ = "achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String)
    name = Column(String)
    description = Column(String)
    icon_asset = Column(String, nullable=True)
    sort_order = Column(Integer)


class Cars(Base):
    __tablename__ = "cars"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    tier = Column(String)
    unlock_level = Column(Integer)
    base_speed = Column(Integer)
    base_acceleration = Column(Integer)
    base_handling = Column(Integer)
    base_nitro = Column(Integer)
    thumbnail_asset = Column(String, nullable=True)
    model_asset = Column(String, nullable=True)
    sort_order = Column(Integer)


class LevelThresholds(Base):
    __tablename__ = "level_thresholds"

    id = Column(Integer, primary_key=True, autoincrement=True)
    level = Column(Integer)
    xp_required = Column(Integer)
    cumulative_xp = Column(Integer)
    coin_reward = Column(Integer)
    unlocks_car_id = Column(Integer, nullable=True)
    badge_title = Column(String, nullable=True)


class PersonalBests(Base):
    __tablename__ = "personal_bests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    track_id = Column(Integer)
    difficulty = Column(String)
    best_score = Column(Integer)
    races_played = Column(Integer)
    last_score = Column(Integer)
    last_raced_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerAchievements(Base):
    __tablename__ = "player_achievements"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    achievement_id = Column(Integer)
    unlocked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerCars(Base):
    __tablename__ = "player_cars"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    car_id = Column(Integer)
    is_unlocked = Column(Integer)
    unlocked_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    paint_color = Column(String)
    livery_pattern = Column(String)
    paint_finish = Column(String)
    body_kit = Column(String)
    wheel_design = Column(String)
    wheel_finish = Column(String)
    engine_level = Column(Integer)
    tires_level = Column(Integer)
    nitro_level = Column(Integer)
    suspension_level = Column(Integer)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PlayerProfiles(Base):
    __tablename__ = "player_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    display_name = Column(String)
    player_level = Column(Integer)
    current_xp = Column(Integer)
    total_coins = Column(Integer)
    selected_car_id = Column(Integer)
    total_races = Column(Integer)
    total_score = Column(Integer)
    rank_title = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class RaceScores(Base):
    __tablename__ = "race_scores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    car_id = Column(Integer)
    track_id = Column(Integer)
    difficulty = Column(String)
    score = Column(Integer)
    base_score = Column(Integer)
    combo_bonus = Column(Integer)
    checkpoint_bonus = Column(Integer)
    nitro_bonus = Column(Integer)
    max_combo_multiplier = Column(Integer)
    xp_earned = Column(Integer)
    coins_earned = Column(Integer)
    is_personal_best = Column(Integer)
    race_duration_seconds = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Tracks(Base):
    __tablename__ = "tracks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    environment = Column(String)
    description = Column(String, nullable=True)
    sort_order = Column(Integer)


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class XpEvents(Base):
    __tablename__ = "xp_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    player_id = Column(Integer)
    source_type = Column(String)
    source_id = Column(Integer, nullable=True)
    xp_amount = Column(Integer)
    level_before = Column(Integer)
    level_after = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


