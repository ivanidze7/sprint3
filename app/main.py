from fastapi import FastAPI, HTTPException, Query
from app.models import PerevalData, SubmitResponse, UpdateResponse, PerevalListResponse
from app.database import DatabaseManager
from typing import List, Optional
import uvicorn

app = FastAPI(
    title="Pereval API",
    description="API для добавления и управления данными о перевалах",
    version="2.0.0"
)

# Инициализируем менеджер базы данных
db_manager = DatabaseManager()


@app.post("/submitData", response_model=SubmitResponse)
async def submit_data(pereval_data: PerevalData):
    """
    Добавляет информацию о новом перевале
    """
    try:
        # Преобразуем Pydantic модель в словарь
        data_dict = pereval_data.dict()

        # Валидируем данные
        if not db_manager.validate_data(data_dict):
            return SubmitResponse(
                status=400,
                message="Недостаточно обязательных полей",
                id=None
            )

        # Добавляем данные в БД
        result = db_manager.add_pereval(data_dict)

        return SubmitResponse(
            status=result['status'],
            message=result['message'],
            id=result['id']
        )

    except Exception as e:
        return SubmitResponse(
            status=500,
            message=f"Ошибка при обработке запроса: {str(e)}",
            id=None
        )


@app.get("/submitData/{pereval_id}", response_model=dict)
async def get_pereval(pereval_id: int):
    """
    Получает информацию о перевале по ID
    """
    try:
        pereval = db_manager.get_pereval_by_id(pereval_id)
        if pereval:
            return pereval
        else:
            raise HTTPException(status_code=404, detail="Перевал не найден")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка сервера: {str(e)}")


@app.patch("/submitData/{pereval_id}", response_model=UpdateResponse)
async def update_pereval(pereval_id: int, pereval_data: PerevalData):
    """
    Обновляет информацию о перевале (только если статус 'new')
    """
    try:
        # Преобразуем Pydantic модель в словарь
        data_dict = pereval_data.dict()

        # Валидируем данные
        if not db_manager.validate_data(data_dict):
            return UpdateResponse(
                state=0,
                message="Недостаточно обязательных полей"
            )

        # Обновляем данные в БД
        result = db_manager.update_pereval(pereval_id, data_dict)

        return UpdateResponse(
            state=result['state'],
            message=result['message']
        )

    except Exception as e:
        return UpdateResponse(
            state=0,
            message=f"Ошибка при обработке запроса: {str(e)}"
        )


@app.get("/submitData/", response_model=List[dict])
async def get_perevals_by_email(user__email: str = Query(..., description="Email пользователя")):
    """
    Получает все перевалы, отправленные пользователем с указанным email
    """
    try:
        perevals = db_manager.get_perevals_by_email(user__email)
        return perevals
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка сервера: {str(e)}")


@app.get("/")
async def root():
    return {"message": "Pereval API v2.0 работает"}


@app.get("/health")
async def health_check():
    """Проверка здоровья приложения"""
    try:
        conn = db_manager.get_connection()
        conn.close()
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "database": "disconnected", "error": str(e)}


if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)