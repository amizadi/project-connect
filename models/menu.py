from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.database.connection import Base


class Menu(Base):
    __tablename__ = "menus"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    url = Column(String, nullable=False)
    order_index = Column(Integer, default=0)
    parent_id = Column(Integer, ForeignKey("menus.id"), nullable=True)

    # رابطه‌ی درختی (زیرمنوها)
    children = relationship("Menu")
