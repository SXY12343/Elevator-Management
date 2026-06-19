-- =============================================
-- 电梯传感器数据监控系统 - 数据库初始化脚本
-- 在 MySQL 中直接执行即可建库建表
-- =============================================

-- 1. 创建数据库（名称与 config.py 中 DB_NAME 保持一致）
CREATE DATABASE IF NOT EXISTS `elevator-system`
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_general_ci;

USE `elevator-system`;

-- =============================================
-- 2. 建表
-- =============================================

-- 2.1 用户表
DROP TABLE IF EXISTS `sensor_data`;
DROP TABLE IF EXISTS `sensors`;
DROP TABLE IF EXISTS `elevators`;
DROP TABLE IF EXISTS `users`;

CREATE TABLE `users` (
  `id`         INT           NOT NULL AUTO_INCREMENT  COMMENT '用户ID',
  `username`   VARCHAR(50)   NOT NULL                 COMMENT '用户名',
  `password`   VARCHAR(100)  NOT NULL                 COMMENT '密码',
  `role`       VARCHAR(20)   NOT NULL DEFAULT 'viewer' COMMENT '角色: admin/operator/viewer',
  `created_at` DATETIME      NULL     DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_username` (`username`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- 2.2 电梯表
CREATE TABLE `elevators` (
  `id`               INT          NOT NULL AUTO_INCREMENT  COMMENT '电梯ID',
  `name`             VARCHAR(50)  NOT NULL                 COMMENT '电梯名称',
  `location`         VARCHAR(100) NOT NULL                 COMMENT '位置',
  `status`           ENUM('normal','warning','fault')
                                  NOT NULL DEFAULT 'normal' COMMENT '状态: 正常/预警/故障',
  `last_maintenance` DATE         NULL                     COMMENT '上次维护日期',
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='电梯表';

-- 2.3 传感器表
CREATE TABLE `sensors` (
  `id`          INT          NOT NULL AUTO_INCREMENT  COMMENT '传感器ID',
  `elevator_id` INT          NOT NULL                 COMMENT '所属电梯ID',
  `type`        VARCHAR(30)  NOT NULL                 COMMENT '传感器类型',
  `max_value`   DOUBLE       NOT NULL                 COMMENT '最大值',
  `min_value`   DOUBLE       NOT NULL                 COMMENT '最小值',
  PRIMARY KEY (`id`),
  KEY `idx_elevator_id` (`elevator_id`),
  CONSTRAINT `fk_sensor_elevator` FOREIGN KEY (`elevator_id`)
    REFERENCES `elevators` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='传感器表';

-- 2.4 传感器数据表
CREATE TABLE `sensor_data` (
  `id`          INT       NOT NULL AUTO_INCREMENT  COMMENT '数据ID',
  `sensor_id`   INT       NOT NULL                 COMMENT '传感器ID',
  `value`       DOUBLE    NOT NULL                 COMMENT '传感器读数',
  `is_abnormal` TINYINT(1) DEFAULT 0               COMMENT '是否异常: 0正常/1异常',
  `timestamp`   DATETIME  DEFAULT CURRENT_TIMESTAMP COMMENT '记录时间',
  PRIMARY KEY (`id`),
  KEY `idx_sensor_id` (`sensor_id`),
  KEY `idx_timestamp` (`timestamp`),
  CONSTRAINT `fk_data_sensor` FOREIGN KEY (`sensor_id`)
    REFERENCES `sensors` (`id`) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='传感器数据表';

-- =============================================
-- 3. 插入测试数据
-- =============================================

-- 3.1 测试用户
INSERT INTO `users` (`username`, `password`, `role`) VALUES
('admin',    'admin123',    'admin'),
('operator', 'operator123', 'operator'),
('viewer',   'viewer123',   'viewer');

-- 3.2 电梯数据（6 部）
INSERT INTO `elevators` (`id`, `name`, `location`, `status`, `last_maintenance`) VALUES
(1, 'A座-1号电梯', 'A座写字楼大堂',    'normal',  '2026-05-19'),
(2, 'A座-2号电梯', 'A座写字楼东侧',    'normal',  '2026-06-03'),
(3, 'B座-1号电梯', 'B座商场中庭',      'warning', '2026-03-20'),
(4, 'B座-2号电梯', 'B座商场地下车库',  'normal',  '2026-06-11'),
(5, 'C座-货运电梯', 'C座工业园仓库区', 'fault',   '2025-12-20'),
(6, 'D座-观光电梯', 'D座酒店大堂',      'normal',  '2026-05-04');

-- 3.3 传感器数据（每部电梯 4~6 个传感器）
-- 电梯1 (A座-1号): temperature, speed, vibration, load_weight, door_sensor
INSERT INTO `sensors` (`id`, `elevator_id`, `type`, `max_value`, `min_value`) VALUES
(1,  1, 'temperature', 60,  -10),
(2,  1, 'speed',        5,    0),
(3,  1, 'vibration',   10,    0),
(4,  1, 'load_weight', 2000,  0),
(5,  1, 'door_sensor',  1,    0);

-- 电梯2 (A座-2号): temperature, speed, vibration, power_current, door_sensor
INSERT INTO `sensors` (`id`, `elevator_id`, `type`, `max_value`, `min_value`) VALUES
(6,  2, 'temperature',   60, -10),
(7,  2, 'speed',          5,   0),
(8,  2, 'vibration',     10,   0),
(9,  2, 'power_current', 50,   0),
(10, 2, 'door_sensor',    1,   0);

-- 电梯3 (B座-1号): temperature, speed, vibration, load_weight, power_current, door_sensor
INSERT INTO `sensors` (`id`, `elevator_id`, `type`, `max_value`, `min_value`) VALUES
(11, 3, 'temperature',   60, -10),
(12, 3, 'speed',          5,   0),
(13, 3, 'vibration',     10,   0),
(14, 3, 'load_weight', 2000,   0),
(15, 3, 'power_current', 50,   0),
(16, 3, 'door_sensor',    1,   0);

-- 电梯4 (B座-2号): temperature, speed, vibration, load_weight, door_sensor
INSERT INTO `sensors` (`id`, `elevator_id`, `type`, `max_value`, `min_value`) VALUES
(17, 4, 'temperature',  60, -10),
(18, 4, 'speed',         5,   0),
(19, 4, 'vibration',    10,   0),
(20, 4, 'load_weight', 2000, 0),
(21, 4, 'door_sensor',   1,   0);

-- 电梯5 (C座-货运): temperature, vibration, load_weight, power_current
INSERT INTO `sensors` (`id`, `elevator_id`, `type`, `max_value`, `min_value`) VALUES
(22, 5, 'temperature',   60, -10),
(23, 5, 'vibration',     10,   0),
(24, 5, 'load_weight', 2000,   0),
(25, 5, 'power_current', 50,   0);

-- 电梯6 (D座-观光): temperature, speed, vibration, load_weight, door_sensor, power_current
INSERT INTO `sensors` (`id`, `elevator_id`, `type`, `max_value`, `min_value`) VALUES
(26, 6, 'temperature',   60, -10),
(27, 6, 'speed',          5,   0),
(28, 6, 'vibration',     10,   0),
(29, 6, 'load_weight', 2000,   0),
(30, 6, 'door_sensor',    1,   0),
(31, 6, 'power_current', 50,   0);

-- =============================================
-- 4. 验证
-- =============================================
SELECT '=== 建表完成，数据统计 ===' AS '';

SELECT 'users' AS `表名`, COUNT(*) AS `记录数` FROM `users`
UNION ALL
SELECT 'elevators', COUNT(*) FROM `elevators`
UNION ALL
SELECT 'sensors', COUNT(*) FROM `sensors`
UNION ALL
SELECT 'sensor_data', COUNT(*) FROM `sensor_data`;
