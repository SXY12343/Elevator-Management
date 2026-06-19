import os
from datetime import timedelta

# 数据库配置 - MySQL
DB_USERNAME = os.environ.get('DB_USERNAME', 'root')
DB_PASSWORD = os.environ.get('DB_PASSWORD', 'sxy120101')
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_PORT = os.environ.get('DB_PORT', '3306')
DB_NAME = os.environ.get('DB_NAME', 'elevator-system')

SQLALCHEMY_DATABASE_URI = f'mysql+pymysql://{DB_USERNAME}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
SQLALCHEMY_TRACK_MODIFICATIONS = False

# JWT配置
JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'elevator-system-secret-key-2024')
JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)

# 服务器配置
SERVER_HOST = '0.0.0.0'
SERVER_PORT = 5000
