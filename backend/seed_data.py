"""
数据库种子数据脚本 - 初始化测试数据
运行方式: python seed_data.py
"""
from app import create_app
from models import db, User, Elevator, Sensor, SensorData
from datetime import datetime, timedelta, date
import random
import math

app = create_app()

with app.app_context():
    print("正在初始化数据库...")

    # 清空旧数据
    SensorData.query.delete()
    Sensor.query.delete()
    Elevator.query.delete()
    User.query.delete()
    db.session.commit()

    # 1. 创建测试用户
    users = [
        User(username='admin', password='admin123', role='admin'),
        User(username='operator', password='operator123', role='operator'),
        User(username='viewer', password='viewer123', role='viewer'),
    ]
    db.session.add_all(users)
    db.session.commit()
    print(f"已创建 {len(users)} 个测试用户")

    # 2. 创建电梯
    elevators = [
        Elevator(name='A座-1号电梯', location='A座写字楼大堂', status='normal',
                 last_maintenance=date.today() - timedelta(days=30)),
        Elevator(name='A座-2号电梯', location='A座写字楼东侧', status='normal',
                 last_maintenance=date.today() - timedelta(days=15)),
        Elevator(name='B座-1号电梯', location='B座商场中庭', status='warning',
                 last_maintenance=date.today() - timedelta(days=90)),
        Elevator(name='B座-2号电梯', location='B座商场地下车库', status='normal',
                 last_maintenance=date.today() - timedelta(days=7)),
        Elevator(name='C座-货运电梯', location='C座工业园仓库区', status='fault',
                 last_maintenance=date.today() - timedelta(days=180)),
        Elevator(name='D座-观光电梯', location='D座酒店大堂', status='normal',
                 last_maintenance=date.today() - timedelta(days=45)),
    ]
    db.session.add_all(elevators)
    db.session.commit()
    print(f"已创建 {len(elevators)} 部电梯")

    # 3. 创建传感器（每部电梯配4-6个传感器）
    sensor_types = ['temperature', 'speed', 'vibration', 'load_weight', 'door_sensor', 'power_current']
    sensor_configs = {
        'temperature': {'min': -10, 'max': 60},
        'speed': {'min': 0, 'max': 5},
        'vibration': {'min': 0, 'max': 10},
        'load_weight': {'min': 0, 'max': 2000},
        'door_sensor': {'min': 0, 'max': 1},
        'power_current': {'min': 0, 'max': 50},
    }

    all_sensors = []
    for elevator in elevators:
        # 每部电梯随机选择4-6种传感器
        num_sensors = random.randint(4, 6)
        selected_types = random.sample(sensor_types, num_sensors)
        for st in selected_types:
            config = sensor_configs[st]
            sensor = Sensor(
                elevator_id=elevator.id,
                type=st,
                max_value=config['max'],
                min_value=config['min']
            )
            all_sensors.append(sensor)

    db.session.add_all(all_sensors)
    db.session.commit()
    print(f"已创建 {len(all_sensors)} 个传感器")

    # 4. 生成传感器历史数据（过去24小时，每5分钟一条）
    print("正在生成传感器历史数据...")
    now = datetime.now()
    data_points = []
    for sensor in all_sensors:
        for i in range(288):  # 24小时 * 60分钟 / 5分钟 = 288条
            timestamp = now - timedelta(minutes=5 * (287 - i))

            # 根据传感器类型生成合理的模拟数据
            if sensor.type == 'temperature':
                base = 25 + 5 * math.sin(i / 30)
                value = round(base + random.uniform(-3, 3), 1)
            elif sensor.type == 'speed':
                base = 3 + 1.5 * math.sin(i / 20)
                value = round(max(0, base + random.uniform(-0.5, 0.5)), 2)
            elif sensor.type == 'vibration':
                base = 3 + 2 * math.sin(i / 40)
                value = round(max(0, base + random.uniform(-1, 1)), 2)
            elif sensor.type == 'load_weight':
                base = 800 + 500 * math.sin(i / 50)
                value = round(max(0, base + random.uniform(-100, 100)), 0)
            elif sensor.type == 'door_sensor':
                value = 1 if random.random() > 0.05 else 0
            elif sensor.type == 'power_current':
                base = 25 + 10 * math.sin(i / 35)
                value = round(max(0, base + random.uniform(-3, 3)), 1)
            else:
                value = round(random.uniform(sensor.min_value, sensor.max_value), 1)

            # 偶尔生成异常数据
            is_abnormal = False
            if random.random() < 0.03:  # 3%的概率生成异常
                value = round(sensor.max_value * 1.2, 1)
                is_abnormal = True

            data_points.append(SensorData(
                sensor_id=sensor.id,
                value=value,
                is_abnormal=is_abnormal,
                timestamp=timestamp
            ))

    db.session.add_all(data_points)
    db.session.commit()
    print(f"已生成 {len(data_points)} 条传感器历史数据")

    print("\n========== 数据初始化完成 ==========")
    print(f"测试账号：")
    print(f"  admin    / admin123    (管理员)")
    print(f"  operator / operator123 (操作员)")
    print(f"  viewer   / viewer123   (观察者)")
    print(f"\nAPI地址: http://localhost:5000/api")
