import os

from dotenv import load_dotenv


load_dotenv()

# Database configuration
DB_NAME = str(os.getenv("DB_NAME"))
DB_USER = str(os.getenv("DB_USER"))
DB_PASSWORD = str(os.getenv("DB_PASSWORD"))
DB_HOST = str(os.getenv("DB_HOST"))
DB_PORT = str(os.getenv("DB_PORT"))
ASYNC_DATABASE_URL = f"postgresql+asyncpg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Password hashing and encryption
PASSWORD_HASH_ROUNDS = str(os.getenv("PASSWORD_HASH_ROUNDS"))
PASSWORD_SALT_SIZE = str(os.getenv("PASSWORD_SALT_SIZE"))

# JWT configuration
# ACCESS
SECRET_ACCESS_KEY = str(os.getenv("SECRET_ACCESS_KEY"))
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 1 * 60 * 24))  # 1 day
ALGORITHM_ACCESS_KEY = str(os.getenv("ALGORITHM_ACCESS_KEY", "HS256"))
# REFRESH
SECRET_REFRESH_KEY = str(os.getenv("SECRET_REFRESH_KEY"))
REFRESH_TOKEN_EXPIRE_MINUTES = int(os.getenv("REFRESH_TOKEN_EXPIRE_MINUTES", 7 * 60 * 24))  # 7 days
ALGORITHM_REFRESH_KEY = str(os.getenv("ALGORITHM_REFRESH_KEY", "HS256"))

# Logging configuration
LOG_LEVEL = str(os.getenv("LOG_LEVEL", "INFO")).upper()
LOG_FORMAT = str(os.getenv("LOG_FORMAT", "detailed"))
LOG_FILE = str(os.getenv("LOG_FILE", "logs/app.log"))
LOG_MAX_SIZE = int(os.getenv("LOG_MAX_SIZE", "10485760"))
LOG_BACKUP_COUNT = int(os.getenv("LOG_BACKUP_COUNT", "5"))

# Documentation access credentials
DOCS_USERNAME = str(os.getenv("DOCS_USERNAME"))
DOCS_PASSWORD = str(os.getenv("DOCS_PASSWORD"))

# Admin user credentials
ADMIN_AUTO_CREATED_EMAIL = str(os.getenv("ADMIN_AUTO_CREATED_EMAIL"))
ADMIN_AUTO_CREATED_PASSWORD = str(os.getenv("ADMIN_AUTO_CREATED_PASSWORD"))
