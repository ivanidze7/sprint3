-- Таблица пользователей
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    fam VARCHAR(100) NOT NULL,
    name VARCHAR(100) NOT NULL,
    otc VARCHAR(100),
    phone VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Основная таблица перевалов
CREATE TABLE IF NOT EXISTS pereval_added (
    id SERIAL PRIMARY KEY,
    date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    raw_data JSONB,
    images JSONB,
    status VARCHAR(20) DEFAULT 'new' CHECK (status IN ('new', 'pending', 'accepted', 'rejected')),
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE
);

-- Таблица координат
CREATE TABLE IF NOT EXISTS coords (
    id SERIAL PRIMARY KEY,
    pereval_id INTEGER UNIQUE REFERENCES pereval_added(id) ON DELETE CASCADE,
    latitude DECIMAL(10, 6) NOT NULL,
    longitude DECIMAL(10, 6) NOT NULL,
    height INTEGER NOT NULL
);

-- Таблица уровней сложности
CREATE TABLE IF NOT EXISTS levels (
    id SERIAL PRIMARY KEY,
    pereval_id INTEGER UNIQUE REFERENCES pereval_added(id) ON DELETE CASCADE,
    winter VARCHAR(10),
    summer VARCHAR(10),
    autumn VARCHAR(10),
    spring VARCHAR(10)
);

-- Таблица изображений
CREATE TABLE IF NOT EXISTS pereval_images (
    id SERIAL PRIMARY KEY,
    pereval_id INTEGER REFERENCES pereval_added(id) ON DELETE CASCADE,
    date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    img BYTEA,
    title VARCHAR(255)
);

-- Создаем индексы для оптимизации
CREATE INDEX IF NOT EXISTS idx_pereval_status ON pereval_added(status);
CREATE INDEX IF NOT EXISTS idx_pereval_user_id ON pereval_added(user_id);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_pereval_added_date ON pereval_added(date_added);