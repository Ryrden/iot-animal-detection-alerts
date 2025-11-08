from sqlalchemy import Column, String, Float, ForeignKey, TIMESTAMP, Text
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from db import Base


class User(Base):
    __tablename__ = "users"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)


class Camera(Base):
    __tablename__ = "camera"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ip = Column(Text, nullable=False)
    code = Column(Text, nullable=True)


class Image(Base):
    __tablename__ = "image"
    id = Column(Text, primary_key=True)  # filename from MinIO (e.g., "20241007T120315Z_a1b2c3d4.jpg")
    image_url_raw = Column(Text, unique=True, nullable=False)
    image_url_processed = Column(Text)
    description = Column(Text)


class Species(Base):
    __tablename__ = "species"
    label = Column(Text, primary_key=True)


class Capture(Base):
    __tablename__ = "capture"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    camera_id = Column(UUID(as_uuid=True), ForeignKey("camera.id", ondelete="SET NULL"))
    image_id = Column(Text, ForeignKey("image.id", ondelete="CASCADE"), unique=True, nullable=False)
    captured_at = Column(TIMESTAMP(timezone=True), nullable=False)
    weather = Column(Text)
    temperature = Column(Float)
    location = Column(Text)

    camera = relationship("Camera")
    image = relationship("Image")
    detections = relationship("Detection", back_populates="capture")


class Detection(Base):
    __tablename__ = "detection"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    species_label = Column(Text, ForeignKey("species.label", ondelete="SET NULL"))
    capture_id = Column(UUID(as_uuid=True), ForeignKey("capture.id", ondelete="CASCADE"), nullable=False)
    confidence = Column(Float, nullable=False)
    bbox = Column(Text)  # Store as text format: ((x1,y1),(x2,y2))

    capture = relationship("Capture", back_populates="detections")
    species = relationship("Species")
