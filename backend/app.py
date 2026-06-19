from flask import Flask
from flask_cors import CORS
from config import SQLALCHEMY_DATABASE_URI, SERVER_HOST, SERVER_PORT
from models import db
from auth import auth_bp
from api import api_bp


def create_app():
    """创建并配置Flask应用"""
    app = Flask(__name__)

    # 数据库配置
    app.config['SQLALCHEMY_DATABASE_URI'] = SQLALCHEMY_DATABASE_URI
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # 初始化数据库
    db.init_app(app)

    # 启用CORS跨域
    CORS(app, resources={r"/api/*": {"origins": "*"}})

    # 注册蓝图
    app.register_blueprint(auth_bp)
    app.register_blueprint(api_bp)

    # 创建数据库表
    with app.app_context():
        db.create_all()

    # 健康检查
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return {'code': 200, 'message': 'Elevator Monitor API is running'}, 200

    return app


if __name__ == '__main__':
    app = create_app()
    print(f"电梯传感器数据监控系统 - 后端服务启动")
    print(f"API地址: http://localhost:{SERVER_PORT}/api")
    print(f"健康检查: http://localhost:{SERVER_PORT}/api/health")
    app.run(host=SERVER_HOST, port=SERVER_PORT, debug=True)
