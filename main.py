from fastapi import FastAPI,HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date
from enum import Enum

app = FastAPI()

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]

class RoomStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    IN_USE = "IN_USE"
    MAINTENANCE = "MAINTENANCE"
    
class RoomSlot(str, Enum):
    MORNING = "MORNING"
    AFTERNOON = "AFTERNOON"
    EVENING = "EVENING"

class Room(BaseModel):
    id : int
    code : str
    name : str
    capacity : int = Field(gt= 0)
    status : RoomStatus
    
class createRoom(BaseModel):
    code : str
    name : str
    capacity : int = Field(gt=0)
    status : RoomStatus

class RoomBooking(BaseModel):
    id : int
    room_id : int
    class_name : str
    student_count : int
    date : date
    slot : RoomSlot

class RoomBookingRespon(BaseModel):
    room_id : str
    class_name : str
    student_count : int
    date : date
    slot : RoomSlot
    
@app.post("/rooms")
def add_room (room : createRoom):
    new_room = Room(
        id = len(rooms) + 1,
        **room.model_dump()
    ).model_dump()
    for rom in rooms:
        if rom["code"] == new_room["code"]:
            return{"message": "code phòng đã có rồi"}
    rooms.append(new_room)
    return{
        "status_code":"200",
        "message": "Thêm thành công",
        "data": new_room
    }

@app.get("/rooms")
def show_course(keyword : Optional[str] = None, status : str = "AVAILABLE", min_capacity: int = 25):
    room_filter = []
    for index, room in enumerate(rooms):
        if keyword is not None and keyword.lower() not in room["name"].lower():
            continue
        else:
            if status == "AVAILABLE" and room["capacity"] > min_capacity:
                room_filter.append(rooms[index])
            else:
                continue
    return room_filter

@app.get("/rooms/{room_id}")
def infor_room(room_id : int):
    found_room = []
    for index, room in enumerate(rooms):
        if room["id"] == room_id:
            return room
    raise HTTPException(status_code=404, detail="Room not found")

@app.put("/rooms/{room_id}")
def update_student(room_id : int, room : createRoom):
    for index, rom in enumerate(rooms):
        if rom["id"] == room_id:
            rooms[index].update(room.model_dump())
            return {
                "status_code": "200",
                "message":"Cập nhật thành công",
                "data": rooms
            }
    return {"message": "Room not found."}

@app.delete("/rooms/{room_id}")
def delete_room(room_id : int):
    for index, rom in enumerate(rooms):
        if rom["id"] == room_id:
            rooms.pop(index)
            return {
                "status_code": "200",
                "message":"Xóa thành công",
                "data": rooms
            }
    return {"message": "Room not found."}

@app.post("/rooms-bookings")
def booking_room (room : RoomBookingRespon):
    book_new_room = RoomBooking(
        id = len(rooms) + 1,
        **room.model_dump()
    ).model_dump()
    for rom in rooms:
        if room.room_id == rom["id"] and rom["status"] == "AVAILABLE":
            room_bookings.append(book_new_room)
            return{
                "status_code":"200",
                "message": "Đặt thành công",
                "data": book_new_room
            }
    return{"message": "phòng đặt đã có người"}

@app.get("/room-bookings")
def show_booking_room():
    return room_bookings
    