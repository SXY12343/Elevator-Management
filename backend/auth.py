import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import Blueprint, request, jsonify
from models import db, User
from config import JWT_SECRET_KEY, JWT_ACCESS_TOKEN_EXPIRES

auth_bp = Blueprint('auth', __name__)


def generate_token(user_id, username, role):
    """生成JWT Token"""
    payload = {
        'user_id': user_id,
        'username': username,
        'role': role,
        'exp': datetime.utcnow() + JWT_ACCESS_TOKEN_EXPIRES,
        'iat': datetime.utcnow()
    }
    return jwt.encode(payload, JWT_SECRET_KEY, algorithm='HS256')


def token_required(f):
    """JWT认证装饰器"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        # 从Authorization头获取token
        auth_header = request.headers.get('Authorization')
        if auth_header and auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]

        if not token:
            return jsonify({'message': '缺少认证Token', 'code': 401}), 401

        try:
            payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=['HS256'])
            request.current_user = payload
        except jwt.ExpiredSignatureError:
            return jsonify({'message': 'Token已过期，请重新登录', 'code': 401}), 401
        except jwt.InvalidTokenError:
            return jsonify({'message': '无效的Token', 'code': 401}), 401

        return f(*args, **kwargs)
    return decorated


@auth_bp.route('/api/auth/login', methods=['POST'])
def login():
    """用户登录接口"""
    data = request.get_json()
    if not data:
        return jsonify({'message': '请提供登录信息', 'code': 400}), 400

    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'message': '用户名和密码不能为空', 'code': 400}), 400

    user = User.query.filter_by(username=username).first()
    if not user:
        return jsonify({'message': '用户名或密码错误', 'code': 401}), 401

    # 明文密码比对（生产环境应使用哈希密码）
    if user.password != password:
        return jsonify({'message': '用户名或密码错误', 'code': 401}), 401

    token = generate_token(user.id, user.username, user.role)

    return jsonify({
        'code': 200,
        'message': '登录成功',
        'data': {
            'token': token,
            'user': user.to_dict()
        }
    }), 200


@auth_bp.route('/api/auth/register', methods=['POST'])
def register():
    """用户注册接口"""
    data = request.get_json()
    if not data:
        return jsonify({'message': '请提供注册信息', 'code': 400}), 400

    username = data.get('username')
    password = data.get('password')
    role = data.get('role', 'viewer')

    if not username or not password:
        return jsonify({'message': '用户名和密码不能为空', 'code': 400}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({'message': '用户名已存在', 'code': 400}), 400

    user = User(username=username, password=password, role=role)
    db.session.add(user)
    db.session.commit()

    token = generate_token(user.id, user.username, user.role)

    return jsonify({
        'code': 200,
        'message': '注册成功',
        'data': {
            'token': token,
            'user': user.to_dict()
        }
    }), 201
