-- CRM系统测试数据脚本
-- 创建时间: 2026-05-14
-- 说明: 为各功能模块添加少量测试数据

-- ========================================
-- 1. 查看现有数据
-- ========================================
SELECT '现有客户数量:' as info, COUNT(*) as count FROM customer;
SELECT '现有用户数量:' as info, COUNT(*) as count FROM user;

-- ========================================
-- 2. 插入线索数据 (lead)
-- ========================================
INSERT INTO lead (name, phone, company_name, source, status, owner_id, create_time, update_time)
SELECT
    CONCAT('潜在客户-', SEQ) as name,
    CONCAT('138', LPAD(SEQ, 8, '0')) as phone,
    CONCAT('公司-', SEQ) as company_name,
    CASE (SEQ % 4)
        WHEN 0 THEN '官网'
        WHEN 1 THEN '展会'
        WHEN 2 THEN '朋友推荐'
        ELSE '网络搜索'
    END as source,
    CASE (SEQ % 3)
        WHEN 0 THEN 'new'
        WHEN 1 THEN 'contacted'
        ELSE 'qualified'
    END as status,
    1 as owner_id,
    DATE_SUB(NOW(), INTERVAL SEQ DAY) as create_time,
    NOW() as update_time
FROM (
    SELECT 1 as SEQ UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
    UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
) t
ON DUPLICATE KEY UPDATE update_time = NOW();

-- ========================================
-- 3. 插入商机数据 (opportunity)
-- ========================================
INSERT INTO opportunity (name, customer_id, amount, stage, probability, owner_id, expected_close_date, create_time, update_time)
SELECT
    CONCAT('商机-', SEQ) as name,
    (SEQ % 10) + 1 as customer_id,
    (SEQ * 50000) + 10000 as amount,
    CASE (SEQ % 5)
        WHEN 0 THEN '初步接触'
        WHEN 1 THEN '需求确认'
        WHEN 2 THEN '方案报价'
        WHEN 3 THEN '商务谈判'
        ELSE '赢单'
    END as stage,
    CASE (SEQ % 5)
        WHEN 0 THEN 10
        WHEN 1 THEN 30
        WHEN 2 THEN 50
        WHEN 3 THEN 80
        ELSE 100
    END as probability,
    1 as owner_id,
    DATE_ADD(NOW(), INTERVAL (SEQ * 7) DAY) as expected_close_date,
    DATE_SUB(NOW(), INTERVAL SEQ DAY) as create_time,
    NOW() as update_time
FROM (
    SELECT 1 as SEQ UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
    UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
) t
ON DUPLICATE KEY UPDATE update_time = NOW();

-- ========================================
-- 4. 插入合同数据 (contract)
-- ========================================
INSERT INTO contract (contract_no, customer_id, opportunity_id, amount, signed_date, start_date, end_date, owner_id, status, create_time, update_time)
SELECT
    CONCAT('HT2026', LPAD(SEQ, 4, '0')) as contract_no,
    (SEQ % 10) + 1 as customer_id,
    SEQ as opportunity_id,
    (SEQ * 80000) + 20000 as amount,
    DATE_SUB(NOW(), INTERVAL SEQ DAY) as signed_date,
    DATE_SUB(NOW(), INTERVAL SEQ DAY) as start_date,
    DATE_ADD(NOW(), INTERVAL (365 * SEQ) DAY) as end_date,
    1 as owner_id,
    CASE (SEQ % 3)
        WHEN 0 THEN 'draft'
        WHEN 1 THEN 'active'
        ELSE 'completed'
    END as status,
    DATE_SUB(NOW(), INTERVAL SEQ DAY) as create_time,
    NOW() as update_time
FROM (
    SELECT 1 as SEQ UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
) t
ON DUPLICATE KEY UPDATE update_time = NOW();

-- ========================================
-- 5. 插入客户回访数据 (follow_up)
-- ========================================
INSERT INTO follow_up (customer_id, visit_type, visit_date, contact_name, contact_phone, content, result, next_visit_date, owner_id, create_time, update_time)
SELECT
    (SEQ % 10) + 1 as customer_id,
    CASE (SEQ % 3)
        WHEN 0 THEN '电话回访'
        WHEN 1 THEN '上门拜访'
        ELSE '视频会议'
    END as visit_type,
    DATE_SUB(NOW(), INTERVAL SEQ DAY) as visit_date,
    CONCAT('联系人-', SEQ) as contact_name,
    CONCAT('139', LPAD(SEQ, 8, '0')) as contact_phone,
    CONCAT('本次回访内容-', SEQ, '，了解客户需求变化...') as content,
    CASE (SEQ % 3)
        WHEN 0 THEN '有意向'
        WHEN 1 THEN '需跟进'
        ELSE '已成交'
    END as result,
    DATE_ADD(NOW(), INTERVAL (SEQ * 7) DAY) as next_visit_date,
    1 as owner_id,
    DATE_SUB(NOW(), INTERVAL SEQ DAY) as create_time,
    NOW() as update_time
FROM (
    SELECT 1 as SEQ UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
) t
ON DUPLICATE KEY UPDATE update_time = NOW();

-- ========================================
-- 6. 插入工单数据 (ticket)
-- ========================================
INSERT INTO ticket (ticket_no, customer_id, title, description, category, priority, status, owner_id, create_time, update_time)
SELECT
    CONCAT('GD2026', LPAD(SEQ, 4, '0')) as ticket_no,
    (SEQ % 10) + 1 as customer_id,
    CONCAT('工单标题-', SEQ) as title,
    CONCAT('工单描述-', SEQ, '，客户反馈的问题详情...') as description,
    CASE (SEQ % 4)
        WHEN 0 THEN '咨询'
        WHEN 1 THEN '投诉'
        WHEN 2 THEN '故障'
        ELSE '其他'
    END as category,
    CASE (SEQ % 3)
        WHEN 0 THEN 'low'
        WHEN 1 THEN 'medium'
        ELSE 'high'
    END as priority,
    CASE (SEQ % 3)
        WHEN 0 THEN 'pending'
        WHEN 1 THEN 'processing'
        ELSE 'resolved'
    END as status,
    1 as owner_id,
    DATE_SUB(NOW(), INTERVAL SEQ DAY) as create_time,
    NOW() as update_time
FROM (
    SELECT 1 as SEQ UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
) t
ON DUPLICATE KEY UPDATE update_time = NOW();

-- ========================================
-- 7. 插入任务数据 (task)
-- ========================================
INSERT INTO task (title, description, due_date, priority, status, owner_id, related_type, related_id, create_time, update_time)
SELECT
    CONCAT('任务-', SEQ) as title,
    CONCAT('任务描述-', SEQ, '，需要完成的工作内容...') as description,
    DATE_ADD(NOW(), INTERVAL (SEQ * 3) DAY) as due_date,
    CASE (SEQ % 3)
        WHEN 0 THEN 'low'
        WHEN 1 THEN 'medium'
        ELSE 'high'
    END as priority,
    CASE (SEQ % 4)
        WHEN 0 THEN 'pending'
        WHEN 1 THEN 'in_progress'
        WHEN 2 THEN 'completed'
        ELSE 'cancelled'
    END as status,
    1 as owner_id,
    'customer' as related_type,
    (SEQ % 10) + 1 as related_id,
    DATE_SUB(NOW(), INTERVAL SEQ DAY) as create_time,
    NOW() as update_time
FROM (
    SELECT 1 as SEQ UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
    UNION SELECT 6 UNION SELECT 7 UNION SELECT 8 UNION SELECT 9 UNION SELECT 10
) t
ON DUPLICATE KEY UPDATE update_time = NOW();

-- ========================================
-- 8. 插入日程提醒数据 (reminder)
-- ========================================
INSERT INTO reminder (title, content, reminder_type, reminder_time, status, owner_id, related_type, related_id, create_time, update_time)
SELECT
    CONCAT('提醒-', SEQ) as title,
    CONCAT('提醒内容-', SEQ, '，需要处理的事项...') as content,
    CASE (SEQ % 3)
        WHEN 0 THEN 'meeting'
        WHEN 1 THEN 'follow_up'
        ELSE 'task'
    END as reminder_type,
    DATE_ADD(NOW(), INTERVAL (SEQ * 24) HOUR) as reminder_time,
    CASE (SEQ % 3)
        WHEN 0 THEN 0
        WHEN 1 THEN 1
        ELSE 0
    END as status,
    1 as owner_id,
    'customer' as related_type,
    (SEQ % 10) + 1 as related_id,
    NOW() as create_time,
    NOW() as update_time
FROM (
    SELECT 1 as SEQ UNION SELECT 2 UNION SELECT 3 UNION SELECT 4 UNION SELECT 5
) t
ON DUPLICATE KEY UPDATE update_time = NOW();

-- ========================================
-- 9. 插入审批数据 (approval)
-- ========================================
INSERT INTO approval (title, approval_type,申请人_id, current_approver_id, status, create_time, update_time)
SELECT
    CONCAT('审批-', SEQ) as title,
    CASE (SEQ % 3)
        WHEN 0 THEN 'contract'
        WHEN 1 THEN 'discount'
        ELSE 'expense'
    END as approval_type,
    1 as 申请人_id,
    1 as current_approver_id,
    CASE (SEQ % 3)
        WHEN 0 THEN 'pending'
        WHEN 1 THEN 'approved'
        ELSE 'rejected'
    END as status,
    DATE_SUB(NOW(), INTERVAL SEQ DAY) as create_time,
    NOW() as update_time
FROM (
    SELECT 1 as SEQ UNION SELECT 2 UNION SELECT 3
) t
ON DUPLICATE KEY UPDATE update_time = NOW();

-- ========================================
-- 10. 验证数据插入结果
-- ========================================
SELECT '线索数据:' as info, COUNT(*) as count FROM lead;
SELECT '商机数据:' as info, COUNT(*) as count FROM opportunity;
SELECT '合同数据:' as info, COUNT(*) as count FROM contract;
SELECT '回访数据:' as info, COUNT(*) as count FROM follow_up;
SELECT '工单数据:' as info, COUNT(*) as count FROM ticket;
SELECT '任务数据:' as info, COUNT(*) as count FROM task;
SELECT '提醒数据:' as info, COUNT(*) as count FROM reminder;
SELECT '审批数据:' as info, COUNT(*) as count FROM approval;
