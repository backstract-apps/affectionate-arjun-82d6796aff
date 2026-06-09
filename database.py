

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-194f396c1e75476cb4ba366d7bf56852-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODEwMDkzNTMsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhYzZkLWZmMDEtNzUxNS05MGY0LTQzMGZmY2MwYTc0YyJdfSwicnciOnsibnMiOlsiMDE5ZWFjNmQtZmYwMS03NTE1LTkwZjQtNDMwZmZjYzBhNzRjIl19fSwicmlkIjoiMjM1YWUzOGEtY2I0My00NWNkLTg4ZmYtNDc5ZWFmNDVlMTNiIn0.DVVuzEsB9xJZbDJB1sPJVA6UJY1MK8l1FcY-9M56uWGeRA1rfNJ_NP8MauHrh6MfQw7RWoINlB6GLlwrTHkzDA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

