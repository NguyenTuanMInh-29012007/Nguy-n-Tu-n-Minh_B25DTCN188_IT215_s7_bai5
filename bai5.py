from fastapi import FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, Any

app = FastAPI()

orders_db = [
    {"id": 1, "code": "SP001", "status": "PENDING"},
    {"id": 2, "code": "SP002", "status": "DELIVERED"},
]


class BassResponse(BaseModel):
    statusCode: int
    message: str
    data: Optional[Any]
    error: Optional[Any]
    timestamp: str
    path: str


def create_response(
    request: Request,
    status_code: int,
    message: str,
    data = None,
    error = None      
):
    response = BassResponse(
        statusCode = status_code,
        message = message,
        data = data,
        error = error,
        timestamp = datetime.now().isoformat(),
        path = request.url.path
    )
    return response


@app.exception_handler(HTTPException)
def http_exeption_handler(request: Request, exc: HTTPException):
    response = create_response(
        request,
        exc.status_code,
        exc.detail,
        None,
        exc.detail
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=response.model_dump()
    )


@app.exception_handler(Exception)
def global_exception_handler(request: Request, exc: Exception):
    response = create_response(
        request,
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        'Internal Server Error',
        None,
        str(exc)
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=response.model_dump()
    )


@app.delete("/orders/{order_id}")
def delete_order(request: Request, order_id: int):
    for order in orders_db:
        if order_id == order['id']:
            if order['status'] == 'DELIVERED':
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail='Đơn hàng này đã được giao, Không thể hủy'
                )
            else:
                order['status'] = 'CANCELLED'
                return create_response(
                    request,
                    status.HTTP_200_OK,
                    'Hủy đơn hàng thành công!',
                    order
                )
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail='Không tìm thấy đơn hàng'
    )