import psycopg2
from psycopg2.extras import RealDictCursor
from typing import Dict, Any, Optional, List
from app.config import settings


class DatabaseManager:
    def __init__(self):
        self.connection_params = {
            "host": settings.DB_HOST,
            "port": settings.DB_PORT,
            "user": settings.DB_LOGIN,
            "password": settings.DB_PASS,
            "database": settings.DB_NAME,
            "cursor_factory": RealDictCursor
        }

    def get_connection(self):
        return psycopg2.connect(**self.connection_params)

    # Существующий метод add_pereval остается без изменений
    def add_pereval(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Добавляет новый перевал в базу данных
        """
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                # 1. Добавляем или получаем пользователя
                user_data = data['user']
                cursor.execute("""
                    INSERT INTO users (email, fam, name, otc, phone)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (email) DO UPDATE SET
                        fam = EXCLUDED.fam,
                        name = EXCLUDED.name,
                        otc = EXCLUDED.otc,
                        phone = EXCLUDED.phone
                    RETURNING id
                """, (
                    user_data['email'],
                    user_data['fam'],
                    user_data['name'],
                    user_data.get('otc', ''),
                    user_data['phone']
                ))
                user_id = cursor.fetchone()['id']

                # 2. Добавляем перевал
                cursor.execute("""
                    INSERT INTO pereval_added (raw_data, images, status, user_id)
                    VALUES (%s, %s, 'new', %s)
                    RETURNING id
                """, (data, data.get('images', []), user_id))
                pereval_id = cursor.fetchone()['id']

                # 3. Добавляем координаты
                coords_data = data['coords']
                cursor.execute("""
                    INSERT INTO coords (pereval_id, latitude, longitude, height)
                    VALUES (%s, %s, %s, %s)
                """, (
                    pereval_id,
                    float(coords_data['latitude']),
                    float(coords_data['longitude']),
                    int(coords_data['height'])
                ))

                # 4. Добавляем уровни сложности
                level_data = data['level']
                cursor.execute("""
                    INSERT INTO levels (pereval_id, winter, summer, autumn, spring)
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    pereval_id,
                    level_data.get('winter', ''),
                    level_data.get('summer', ''),
                    level_data.get('autumn', ''),
                    level_data.get('spring', '')
                ))

                # 5. Добавляем изображения (если есть)
                images = data.get('images', [])
                for img in images:
                    img_data = img.get('data', '')
                    cursor.execute("""
                        INSERT INTO pereval_images (pereval_id, img, title)
                        VALUES (%s, %s, %s)
                    """, (pereval_id, img_data, img.get('title', '')))

                conn.commit()
                return {'status': 200, 'message': None, 'id': pereval_id}

        except Exception as e:
            conn.rollback()
            return {'status': 500, 'message': f'Ошибка базы данных: {str(e)}', 'id': None}
        finally:
            conn.close()

    def get_pereval_by_id(self, pereval_id: int) -> Optional[Dict[str, Any]]:
        """
        Получает запись о перевале по ID
        """
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT 
                        pa.id,
                        pa.date_added,
                        pa.raw_data,
                        pa.images,
                        pa.status,
                        u.email,
                        u.fam,
                        u.name,
                        u.otc,
                        u.phone,
                        c.latitude,
                        c.longitude,
                        c.height,
                        l.winter,
                        l.summer,
                        l.autumn,
                        l.spring
                    FROM pereval_added pa
                    LEFT JOIN users u ON pa.user_id = u.id
                    LEFT JOIN coords c ON pa.id = c.pereval_id
                    LEFT JOIN levels l ON pa.id = l.pereval_id
                    WHERE pa.id = %s
                """, (pereval_id,))

                result = cursor.fetchone()
                if result:
                    return dict(result)
                return None

        except Exception as e:
            print(f"Error getting pereval by id: {e}")
            return None
        finally:
            conn.close()

    def update_pereval(self, pereval_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Обновляет запись о перевале (только если статус 'new')
        """
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                # Проверяем статус перевала
                cursor.execute("SELECT status FROM pereval_added WHERE id = %s", (pereval_id,))
                pereval = cursor.fetchone()

                if not pereval:
                    return {'state': 0, 'message': 'Запись не найдена'}

                if pereval['status'] != 'new':
                    return {'state': 0, 'message': 'Можно редактировать только записи со статусом "new"'}

                # Обновляем raw_data
                cursor.execute("""
                    UPDATE pereval_added 
                    SET raw_data = %s, images = %s 
                    WHERE id = %s
                """, (data, data.get('images', []), pereval_id))

                # Обновляем координаты
                coords_data = data['coords']
                cursor.execute("""
                    UPDATE coords 
                    SET latitude = %s, longitude = %s, height = %s 
                    WHERE pereval_id = %s
                """, (
                    float(coords_data['latitude']),
                    float(coords_data['longitude']),
                    int(coords_data['height']),
                    pereval_id
                ))

                # Обновляем уровни сложности
                level_data = data['level']
                cursor.execute("""
                    UPDATE levels 
                    SET winter = %s, summer = %s, autumn = %s, spring = %s 
                    WHERE pereval_id = %s
                """, (
                    level_data.get('winter', ''),
                    level_data.get('summer', ''),
                    level_data.get('autumn', ''),
                    level_data.get('spring', ''),
                    pereval_id
                ))

                # Удаляем старые изображения и добавляем новые
                cursor.execute("DELETE FROM pereval_images WHERE pereval_id = %s", (pereval_id,))

                images = data.get('images', [])
                for img in images:
                    img_data = img.get('data', '')
                    cursor.execute("""
                        INSERT INTO pereval_images (pereval_id, img, title)
                        VALUES (%s, %s, %s)
                    """, (pereval_id, img_data, img.get('title', '')))

                conn.commit()
                return {'state': 1, 'message': 'Запись успешно обновлена'}

        except Exception as e:
            conn.rollback()
            return {'state': 0, 'message': f'Ошибка при обновлении: {str(e)}'}
        finally:
            conn.close()

    def get_perevals_by_email(self, email: str) -> List[Dict[str, Any]]:
        """
        Получает все перевалы пользователя по email
        """
        conn = self.get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT 
                        pa.id,
                        pa.date_added,
                        pa.status,
                        pa.raw_data->>'beauty_title' as beauty_title,
                        pa.raw_data->>'title' as title,
                        u.email,
                        u.fam,
                        u.name,
                        u.otc
                    FROM pereval_added pa
                    JOIN users u ON pa.user_id = u.id
                    WHERE u.email = %s
                    ORDER BY pa.date_added DESC
                """, (email,))

                results = cursor.fetchall()
                return [dict(row) for row in results]

        except Exception as e:
            print(f"Error getting perevals by email: {e}")
            return []
        finally:
            conn.close()

    def validate_data(self, data: Dict[str, Any]) -> bool:
        """
        Проверяет обязательные поля в данных
        """
        required_fields = ['beauty_title', 'title', 'add_time', 'user', 'coords', 'level']

        for field in required_fields:
            if field not in data:
                return False

        # Проверяем обязательные поля пользователя
        user_required = ['email', 'fam', 'name', 'phone']
        for field in user_required:
            if field not in data['user']:
                return False

        # Проверяем обязательные поля координат
        coords_required = ['latitude', 'longitude', 'height']
        for field in coords_required:
            if field not in data['coords']:
                return False

        return True