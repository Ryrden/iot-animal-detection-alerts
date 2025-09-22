from sqlalchemy import Column, String, Float, ForeignKey, TIMESTAMP, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from db import Base
from sqlalchemy.orm import relationship

class User(Base):
    __tablename__ = "users"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)

class Camera(Base):
    __tablename__ = "camera"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    ip = Column(Text, nullable=False)
    code = Column(Text, nullable=False)

class Image(Base):
    __tablename__ = "image"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    image_url_raw = Column(Text, nullable=False)
    image_url_processed = Column(Text)
    description = Column(Text)


class Species(Base):
    __tablename__ = "species"
    label = Column(Text, primary_key=True)
    name = Column(Text, nullable=False)


class Capture(Base):
    __tablename__ = "capture"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    camera_id = Column(UUID(as_uuid=True), ForeignKey("camera.id", ondelete="SET NULL"))
    image_id = Column(UUID(as_uuid=True), ForeignKey("image.id", ondelete="CASCADE"), nullable=False)
    captured_at = Column(TIMESTAMP(timezone=True), nullable=False)
    weather = Column(Text)
    location = Column(Text)

    camera = relationship("Camera", lazy="joined")
    image = relationship("Image", lazy="joined")
    detections = relationship("Detection", back_populates="capture")


class Detection(Base):
    __tablename__ = "detection"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    species_label = Column(Text, ForeignKey("species.label", ondelete="SET NULL"))
    capture_id = Column(UUID(as_uuid=True), ForeignKey("capture.id", ondelete="CASCADE"), nullable=False)
    image_id = Column(UUID(as_uuid=True), ForeignKey("image.id", ondelete="SET NULL"))
    confidence = Column(Float, nullable=False)
    bbox = Column(Text)  # simplificado

    capture = relationship("Capture", back_populates="detections", lazy="joined")
    image = relationship("Image", lazy="joined")
    species = relationship("Species", lazy="joined")