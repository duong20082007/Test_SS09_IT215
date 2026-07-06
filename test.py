from fastapi import FastAPI, Request, HTTPException, status
from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

app = FastAPI() 

tickets_db = [
    {"id": 1, "movie_name": "Doctor Strange 3", "room_code": "IMAX-01", "quantity": 2, "status": "confirmed", "created_at": "2026-07-01T19:00:00Z"},
    {"id": 2, "movie_name": "Avatar 3", "room_code": "PREMIUM-02", "quantity": 1, "status": "confirmed", "created_at": "2026-07-01T20:15:00Z"}
]

class BaseResponse(BaseModel):
    status_code: int
    message: str
    data: Optional[Any]
    error: Optional[str]
    timestamp: str
    path: str
    
def create_response(request: Request, status_code: int, message: str, data = None, error = None):
    return BaseResponse(
        status_code=status_code,
        message=message,
        data=data,
        error=error,
        timestamp=datetime.now().isoformat(),
        path=request.url.path
    )

@app.exception_handler(HTTPException)
def http_exception_handler(request: Request, exc: HTTPException):
    response = create_response(request, exc.status_code, 'Failed', error=exc.detail)
    return JSONResponse(
        status_code=exc.status_code,
        content=response.model_dump()
    )
    
@app.exception_handler(Exception)
def http_exception_handler(request: Request, exc: Exception):
    response = create_response(request, status.HTTP_500_INTERNAL_SERVER_ERROR, 'Failed', error=str(exc))
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=response.model_dump()
    )
    
@app.exception_handler(Exception)
def http_exception_handler(request: Request, exc: Exception):
    response = create_response(request, status.HTTP_500_INTERNAL_SERVER_ERROR, 'Failed', error=str(exc))
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=response.model_dump()
    )
    
@app.exception_handler(RequestValidationError)
def http_exception_handler(request: Request, exc: RequestValidationError):
    response = create_response(request, status.HTTP_422_UNPROCESSABLE_CONTENT, 'Failed', error=exc.errors())
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=response.model_dump()
    )

@app.get('/tickets')
def get_tickets(request: Request):
    if not tickets_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail='Danh sách vé trống'
        )
    return create_response(request, status.HTTP_200_OK, 'Lấy danh sách vé thành công!', data= tickets_db)

class CreateTickets(BaseModel):
    movie_name: str = Field(min_length=1)
    room_code : str = Field(min_length=1)
    quantity : int = Field(ge=1, le=10)

@app.post('/tickets')
def create_ticket(request: Request, new_ticket: CreateTickets):
    for ticket in tickets_db:
        if ticket['movie_name'] == new_ticket.movie_name and ticket['room_code'] == new_ticket.room_code:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail='ERR-CINE-01: Ticket conflict for movie and room combination.'
            )
    new_movies = {
        'id': max((t.get('id') for t in tickets_db) , default=0) + 1,
        'movie_name': new_ticket.movie_name,
        'room_code': new_ticket.room_code.upper(),
        'quantity': new_ticket.quantity,
        "status": "confirmed",
        'created_at': datetime.now().isoformat()
    }
    tickets_db.append(new_movies) 
    return create_response(request, status.HTTP_201_CREATED, 'Đặt vé thành công!')

@app.delete('/tickets/{ticket_id}')
def delete_ticket(request: Request, ticket_id: int):
    for ticket in tickets_db:
        if ticket.get('id') == ticket_id:
            tickets_db.remove(ticket)
            return create_response(request, status.HTTP_200_OK, 'Hủy vé thành công!')  
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail='ERR-CINE-02: Ticket ID does not exist.'
    )
