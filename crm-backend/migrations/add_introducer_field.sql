-- 客户表添加介绍人字段
-- 执行时间: 2026-05-12
-- 功能说明: 为客户表添加介绍人相关字段，用于记录客户来源和统计介绍人业绩

-- 添加介绍人姓名字段
ALTER TABLE customer ADD COLUMN introducer VARCHAR(100) DEFAULT NULL COMMENT '介绍人姓名' AFTER converted_from_lead_id;

-- 添加与介绍人关系字段
ALTER TABLE customer ADD COLUMN introducer_relation VARCHAR(50) DEFAULT '' COMMENT '与介绍人关系' AFTER introducer;

-- 为介绍人字段创建索引（用于后续业绩统计查询）
CREATE INDEX ix_customer_introducer ON customer(introducer);

-- 验证字段是否添加成功
-- SELECT column_name, column_type, column_comment FROM information_schema.columns WHERE table_name = 'customer' AND column_name IN ('introducer', 'introducer_relation');
