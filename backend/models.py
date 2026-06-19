from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    """用户表"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='viewer')
    created_at = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else None
        }


class Elevator(db.Model):
    """电梯表"""
    __tablename__ = 'elevators'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    status = db.Column(db.Enum('normal', 'warning', 'fault'), nullable=False, default='normal')
    last_maintenance = db.Column(db.Date, nullable=True)

    # 关联传感器
    sensors = db.relationship('Sensor', backref='elevator', lazy='dynamic',
                              cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'location': self.location,
            'status': self.status,
            'last_maintenance': self.last_maintenance.strftime('%Y-%m-%d') if self.last_maintenance else None
        }


class Sensor(db.Model):
    """传感器表"""
    __tablename__ = 'sensors'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    elevator_id = db.Column(db.Integer, db.ForeignKey('elevators.id'), nullable=False)
    type = db.Column(db.String(30), nullable=False)
    max_value = db.Column(db.Float, nullable=False)
    min_value = db.Column(db.Float, nullable=False)

    # 关联传感器数据
    sensor_data = db.relationship('SensorData', backref='sensor', lazy='dynamic',
                                  cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'elevator_id': self.elevator_id,
            'type': self.type,
            'max_value': self.max_value,
            'min_value': self.min_value
        }


class SensorData(db.Model):
    """传感器数据表"""
    __tablename__ = 'sensor_data'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    sensor_id = db.Column(db.Integer, db.ForeignKey('sensors.id'), nullable=False)
    value = db.Column(db.Float, nullable=False)
    is_abnormal = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.DateTime, default=datetime.now)

    def to_dict(self):
        return {
            'id': self.id,
            'sensor_id': self.sensor_id,
            'value': self.value,
            'is_abnormal': self.is_abnormal,
            'timestamp': self.timestamp.strftime('%Y-%m-%d %H:%M:%S') if self.timestamp else None
        }
