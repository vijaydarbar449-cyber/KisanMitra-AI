from sqlalchemy import Column, Integer, String, Date, Boolean, ForeignKey, Text
from database.database import Base


class CropTask(Base):
    __tablename__ = "crop_tasks"

    id = Column(Integer, primary_key=True, index=True)
    farm_id = Column(Integer, ForeignKey("farms.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    task_date = Column(Date, nullable=False)
    category = Column(String, nullable=True)

    is_completed = Column(Boolean, default=False)