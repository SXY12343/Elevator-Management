from flask import Blueprint, request, jsonify
from models import db, Elevator, Sensor, SensorData
from auth import token_required
from datetime import datetime

api_bp = Blueprint('api', __name__)


# ==================== 电梯管理 API ====================

@api_bp.route('/api/elevators', methods=['GET'])
@token_required
def get_elevators():
    """获取所有电梯列表（支持状态筛选和搜索）"""
    status_filter = request.args.get('status')
    search = request.args.get('search')

    query = Elevator.query

    if status_filter:
        query = query.filter_by(status=status_filter)
    if search:
        query = query.filter(
            db.or_(
                Elevator.name.like(f'%{search}%'),
                Elevator.location.like(f'%{search}%')
            )
        )

    elevators = query.order_by(Elevator.id.asc()).all()
    result = []
    for elevator in elevators:
        elevator_dict = elevator.to_dict()
        # 统计传感器数量
        sensor_count = Sensor.query.filter_by(elevator_id=elevator.id).count()
        # 统计异常数据数量
        abnormal_count = SensorData.query.join(Sensor).filter(
            Sensor.elevator_id == elevator.id,
            SensorData.is_abnormal == True
        ).count()
        elevator_dict['sensor_count'] = sensor_count
        elevator_dict['abnormal_count'] = abnormal_count
        result.append(elevator_dict)

    return jsonify({
        'code': 200,
        'message': '获取成功',
        'data': result
    }), 200


@api_bp.route('/api/elevators/<int:elevator_id>', methods=['GET'])
@token_required
def get_elevator_detail(elevator_id):
    """获取电梯详情（含传感器列表）"""
    elevator = Elevator.query.get(elevator_id)
    if not elevator:
        return jsonify({'message': '电梯不存在', 'code': 404}), 404

    elevator_dict = elevator.to_dict()

    # 获取关联传感器
    sensors = Sensor.query.filter_by(elevator_id=elevator_id).all()
    sensors_list = []
    for sensor in sensors:
        sensor_dict = sensor.to_dict()
        # 获取每个传感器的最新数据
        latest_data = SensorData.query.filter_by(sensor_id=sensor.id)\
            .order_by(SensorData.timestamp.desc()).first()
        if latest_data:
            sensor_dict['latest_value'] = latest_data.value
            sensor_dict['latest_is_abnormal'] = latest_data.is_abnormal
            sensor_dict['latest_timestamp'] = latest_data.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        sensors_list.append(sensor_dict)

    elevator_dict['sensors'] = sensors_list

    return jsonify({
        'code': 200,
        'message': '获取成功',
        'data': elevator_dict
    }), 200


@api_bp.route('/api/elevators', methods=['POST'])
@token_required
def create_elevator():
    """创建新电梯"""
    data = request.get_json()
    if not data:
        return jsonify({'message': '请提供电梯信息', 'code': 400}), 400

    name = data.get('name')
    location = data.get('location')
    status = data.get('status', 'normal')
    last_maintenance = data.get('last_maintenance')

    if not name or not location:
        return jsonify({'message': '电梯名称和位置不能为空', 'code': 400}), 400

    if status not in ['normal', 'warning', 'fault']:
        return jsonify({'message': '状态值无效', 'code': 400}), 400

    elevator = Elevator(name=name, location=location, status=status)
    if last_maintenance:
        elevator.last_maintenance = datetime.strptime(last_maintenance, '%Y-%m-%d').date()
    else:
        elevator.last_maintenance = datetime.now().date()

    db.session.add(elevator)
    db.session.commit()

    return jsonify({
        'code': 201,
        'message': '创建成功',
        'data': elevator.to_dict()
    }), 201


@api_bp.route('/api/elevators/<int:elevator_id>', methods=['PUT'])
@token_required
def update_elevator(elevator_id):
    """更新电梯信息"""
    elevator = Elevator.query.get(elevator_id)
    if not elevator:
        return jsonify({'message': '电梯不存在', 'code': 404}), 404

    data = request.get_json()
    if not data:
        return jsonify({'message': '请提供更新的信息', 'code': 400}), 400

    if 'name' in data:
        elevator.name = data['name']
    if 'location' in data:
        elevator.location = data['location']
    if 'status' in data:
        if data['status'] not in ['normal', 'warning', 'fault']:
            return jsonify({'message': '状态值无效', 'code': 400}), 400
        elevator.status = data['status']
    if 'last_maintenance' in data:
        elevator.last_maintenance = datetime.strptime(data['last_maintenance'], '%Y-%m-%d').date()

    db.session.commit()

    return jsonify({
        'code': 200,
        'message': '更新成功',
        'data': elevator.to_dict()
    }), 200


@api_bp.route('/api/elevators/<int:elevator_id>', methods=['DELETE'])
@token_required
def delete_elevator(elevator_id):
    """删除电梯"""
    elevator = Elevator.query.get(elevator_id)
    if not elevator:
        return jsonify({'message': '电梯不存在', 'code': 404}), 404

    db.session.delete(elevator)
    db.session.commit()

    return jsonify({
        'code': 200,
        'message': '删除成功',
        'data': None
    }), 200


# ==================== 传感器 API ====================

@api_bp.route('/api/elevators/<int:elevator_id>/sensors', methods=['GET'])
@token_required
def get_elevator_sensors(elevator_id):
    """获取电梯的所有传感器"""
    elevator = Elevator.query.get(elevator_id)
    if not elevator:
        return jsonify({'message': '电梯不存在', 'code': 404}), 404

    sensors = Sensor.query.filter_by(elevator_id=elevator_id).all()
    result = []
    for sensor in sensors:
        sensor_dict = sensor.to_dict()
        # 最新数据
        latest_data = SensorData.query.filter_by(sensor_id=sensor.id)\
            .order_by(SensorData.timestamp.desc()).first()
        if latest_data:
            sensor_dict['latest_value'] = latest_data.value
            sensor_dict['latest_is_abnormal'] = latest_data.is_abnormal
            sensor_dict['latest_timestamp'] = latest_data.timestamp.strftime('%Y-%m-%d %H:%M:%S')
        result.append(sensor_dict)

    return jsonify({
        'code': 200,
        'message': '获取成功',
        'data': result
    }), 200


@api_bp.route('/api/elevators/<int:elevator_id>/sensors', methods=['POST'])
@token_required
def create_sensor(elevator_id):
    """为电梯添加传感器"""
    elevator = Elevator.query.get(elevator_id)
    if not elevator:
        return jsonify({'message': '电梯不存在', 'code': 404}), 404

    data = request.get_json()
    if not data:
        return jsonify({'message': '请提供传感器信息', 'code': 400}), 400

    sensor_type = data.get('type')
    max_value = data.get('max_value')
    min_value = data.get('min_value')

    if not sensor_type or max_value is None or min_value is None:
        return jsonify({'message': '传感器类型、最大值和最小值不能为空', 'code': 400}), 400

    sensor = Sensor(
        elevator_id=elevator_id,
        type=sensor_type,
        max_value=max_value,
        min_value=min_value
    )
    db.session.add(sensor)
    db.session.commit()

    return jsonify({
        'code': 201,
        'message': '传感器添加成功',
        'data': sensor.to_dict()
    }), 201


# ==================== 传感器数据 API ====================

@api_bp.route('/api/sensors/<int:sensor_id>/data', methods=['GET'])
@token_required
def get_sensor_data(sensor_id):
    """获取传感器历史数据（支持分页和时间筛选）"""
    sensor = Sensor.query.get(sensor_id)
    if not sensor:
        return jsonify({'message': '传感器不存在', 'code': 404}), 404

    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    limit = request.args.get('limit', type=int)  # 最新N条

    if limit:
        # 获取最新N条
        data_list = SensorData.query.filter_by(sensor_id=sensor_id)\
            .order_by(SensorData.timestamp.desc()).limit(limit).all()
        result = [d.to_dict() for d in reversed(data_list)]
        total = len(result)
    else:
        pagination = SensorData.query.filter_by(sensor_id=sensor_id)\
            .order_by(SensorData.timestamp.desc())\
            .paginate(page=page, per_page=per_page, error_out=False)
        result = [d.to_dict() for d in reversed(pagination.items)]
        total = pagination.total

    return jsonify({
        'code': 200,
        'message': '获取成功',
        'data': {
            'sensor': sensor.to_dict(),
            'records': result,
            'total': total,
            'page': page,
            'per_page': per_page
        }
    }), 200


@api_bp.route('/api/sensors/<int:sensor_id>/data', methods=['POST'])
@token_required
def add_sensor_data(sensor_id):
    """添加传感器数据"""
    sensor = Sensor.query.get(sensor_id)
    if not sensor:
        return jsonify({'message': '传感器不存在', 'code': 404}), 404

    data = request.get_json()
    if not data or 'value' not in data:
        return jsonify({'message': '请提供传感器数值', 'code': 400}), 400

    value = data['value']
    # 自动判断是否异常（超出范围）
    is_abnormal = data.get('is_abnormal', False)
    if value > sensor.max_value or value < sensor.min_value:
        is_abnormal = True

    sensor_data = SensorData(
        sensor_id=sensor_id,
        value=value,
        is_abnormal=is_abnormal
    )
    db.session.add(sensor_data)
    db.session.commit()

    # 如果数据异常，更新电梯状态为warning
    elevator = Elevator.query.get(sensor.elevator_id)
    if is_abnormal and elevator and elevator.status == 'normal':
        elevator.status = 'warning'
        db.session.commit()

    return jsonify({
        'code': 201,
        'message': '数据添加成功',
        'data': sensor_data.to_dict()
    }), 201


# ==================== 全局异常数据 API ====================

@api_bp.route('/api/sensors/abnormal', methods=['GET'])
@token_required
def get_all_abnormal_data():
    """获取所有传感器的异常数据（全局异常日志，分页）"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    elevator_id = request.args.get('elevator_id', type=int)  # 可选：按电梯筛选

    # 关联查询：sensor_data JOIN sensors JOIN elevators
    query = db.session.query(
        SensorData, Sensor, Elevator
    ).join(
        Sensor, SensorData.sensor_id == Sensor.id
    ).join(
        Elevator, Sensor.elevator_id == Elevator.id
    ).filter(
        SensorData.is_abnormal == True
    )

    if elevator_id:
        query = query.filter(Elevator.id == elevator_id)

    query = query.order_by(SensorData.timestamp.desc())

    total = query.count()
    rows = query.offset((page - 1) * per_page).limit(per_page).all()

    records = []
    for sd, sensor, elevator in rows:
        records.append({
            'id': sd.id,
            'value': sd.value,
            'is_abnormal': sd.is_abnormal,
            'timestamp': sd.timestamp.strftime('%Y-%m-%d %H:%M:%S') if sd.timestamp else None,
            'sensor_id': sensor.id,
            'sensor_type': sensor.type,
            'sensor_max': sensor.max_value,
            'sensor_min': sensor.min_value,
            'elevator_id': elevator.id,
            'elevator_name': elevator.name,
            'elevator_location': elevator.location,
            'elevator_status': elevator.status,
        })

    return jsonify({
        'code': 200,
        'message': '获取成功',
        'data': {
            'records': records,
            'total': total,
            'page': page,
            'per_page': per_page
        }
    }), 200


# ==================== 仪表盘统计 API ====================

@api_bp.route('/api/dashboard/stats', methods=['GET'])
@token_required
def get_dashboard_stats():
    """获取仪表盘统计数据"""
    total_elevators = Elevator.query.count()
    normal_count = Elevator.query.filter_by(status='normal').count()
    warning_count = Elevator.query.filter_by(status='warning').count()
    fault_count = Elevator.query.filter_by(status='fault').count()
    total_sensors = Sensor.query.count()
    abnormal_data_count = SensorData.query.filter_by(is_abnormal=True).count()

    return jsonify({
        'code': 200,
        'message': '获取成功',
        'data': {
            'total_elevators': total_elevators,
            'normal_count': normal_count,
            'warning_count': warning_count,
            'fault_count': fault_count,
            'total_sensors': total_sensors,
            'abnormal_data_count': abnormal_data_count
        }
    }), 200


@api_bp.route('/api/elevators/<int:elevator_id>/chart', methods=['GET'])
@token_required
def get_elevator_chart_data(elevator_id):
    """获取电梯传感器图表数据（最新100条）"""
    elevator = Elevator.query.get(elevator_id)
    if not elevator:
        return jsonify({'message': '电梯不存在', 'code': 404}), 404

    sensors = Sensor.query.filter_by(elevator_id=elevator_id).all()
    chart_data = {}
    for sensor in sensors:
        data_list = SensorData.query.filter_by(sensor_id=sensor.id)\
            .order_by(SensorData.timestamp.desc()).limit(100).all()
        chart_data[sensor.type] = {
            'sensor_id': sensor.id,
            'min': sensor.min_value,
            'max': sensor.max_value,
            'data': [d.to_dict() for d in reversed(data_list)]
        }

    return jsonify({
        'code': 200,
        'message': '获取成功',
        'data': {
            'elevator_name': elevator.name,
            'sensors': chart_data
        }
    }), 200
