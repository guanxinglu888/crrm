# 数据库迁移与安全配置指南

## 📅 更新时间：2025-05-09

---

## ✅ 已完成的改进

### 1. 安全配置更新

#### 1.1 SECRET_KEY 更新
- **旧值**: `crm-secret-key-please-change-in-production-2024` (弱密钥)
- **新值**: `u09IJkRKtrv1SzQzYp9J2-J8q0G8-lLsGF7ZvIR6a8E` (强随机密钥)
- **生成方式**: Python secrets.token_urlsafe(32)
- **安全性**: 符合生产环境要求（32字节随机字符串）

#### 1.2 数据库密码更新
- **旧值**: `123456` (弱密码，易被破解)
- **新值**: `6vp28EtUeX9Mo9Y7NoeoMg` (强密码)
- **生成方式**: Python secrets.token_urlsafe(16)
- **安全性**: 16字节随机字符串，符合安全标准

#### 1.3 配置文件更新清单
- ✅ `.env` - 已更新所有敏感配置
- ✅ `alembic.ini` - 已同步数据库连接密码
- ✅ `app/core/config.py` - 添加ENVIRONMENT字段和extra配置
- ✅ `.env.template` - 保持完整的生产环境模板

### 2. 依赖安装完成
- ✅ 安装了所有Python依赖（requirements.txt）
- ✅ 安装了Alembic数据库迁移工具（v1.18.4）
- ✅ 虚拟环境已准备就绪

---

## ⚠️ 需要手动执行的步骤

### 步骤1：更新MySQL root用户密码

由于我们更改了.env文件中的数据库密码，您需要在MySQL中同步更新：

**方法A：使用MySQL命令行**
```sql
-- 登录MySQL（使用旧密码）
mysql -u root -p123456

-- 更新root密码为新密码
ALTER USER 'root'@'localhost' IDENTIFIED BY '6vp28EtUeX9Mo9Y7NoeoMg';
FLUSH PRIVILEGES;

-- 退出
EXIT;
```

**方法B：如果忘记旧密码，重置密码**
```bash
# 停止MySQL服务
net stop mysql

# 以跳过权限模式启动MySQL
mysqld --skip-grant-tables

# 新开终端，登录并重置
mysql -u root
UPDATE mysql.user SET authentication_string=PASSWORD('6vp28EtUeX9Mo9Y7NoeoMg') WHERE User='root';
FLUSH PRIVILEGES;
EXIT;

# 重启MySQL服务正常启动
net start mysql
```

**验证密码更新成功**：
```bash
mysql -u root -p6vp28EtUeX9Mo9Y7NoeoMg -e "SELECT 'Password updated successfully!'"
```

### 步骤2：运行数据库迁移

**前提条件**：
- MySQL服务正在运行
- root用户密码已更新为: `6vp28EtUeX9Mo9Y7NoeoMg`
- 数据库 `crm_system` 已创建（如不存在会自动创建）

**执行迁移命令**：
```bash
cd crm-backend

# 检查当前迁移版本
d:\ys\crrm\.venv\Scripts\python.exe -m alembic current

# 查看待执行的迁移
d:\ys\crrm\.venv\Scripts\python.exe -m alembic history

# 执行迁移到最新版本
d:\ys\crrm\.venv\Scripts\python.exe -m alembic upgrade head

# 验证迁移结果
d:\ys\crrm\.venv\Scripts\python.exe -m alembic current
```

**预期输出示例**：
```
INFO  [alembic.runtime.migration] Running upgrade  -> 27ea6fd59d1d, initial schema
INFO  [alembic.runtime.migration] Running upgrade 27ea6fd59d1d -> 50d58b3f5675, add fk constraints step by step

Current revision(s): 50d58b3f5675
```

### 步骤3：测试数据库连接

```bash
cd crm-backend
d:\ys\crrm\.venv\Scripts\python.exe check_db_connection.py
```

**预期输出**：
```
============================================================
🔍 检查数据库连接...
============================================================
✅ 数据库连接成功！
   数据库: crm_system
   主机: localhost:3306
   MySQL版本: 8.0.xx
```

---

## 📊 迁移文件说明

项目包含2个Alembic迁移文件：

### 迁移1：初始表结构 (27ea6fd59d1d)
**文件**: `alembic/versions/27ea6fd59d1d_initial_schema_with_fk_and_indexes.py`

**创建的表**：
- 用户表 (user)
- 客户表 (customer)
- 线索表 (lead)
- 商机表 (opportunity)
- 合同表 (contract)
- 产品表 (product)
- 报价单表 (quotation)
- 交付记录表 (delivery_record)
- 回访记录表 (follow_record)
- 成本利润表 (cost_profit)
- 审批请求表 (approval_request)
- 审批节点表 (approval_node)
- 以及其他业务表...

**创建的索引**：
- 外键索引
- 状态字段索引
- 查询优化索引
- 复合索引

### 迁移2：外键约束 (50d58b3f5675)
**文件**: `alembic/versions/50d58b3f5675_add_fk_constraints_step_by_step.py`

**添加的内容**：
- 表间外键关系约束
- 数据完整性保障
- 级联删除/更新规则

---

## 🔐 安全最佳实践

### 生产环境部署前必做

1. **✅ 密钥管理** (已完成)
   - 使用强随机SECRET_KEY
   - 使用复杂数据库密码
   - 定期轮换密钥（建议每90天）

2. **⏳ 待执行**
   - [ ] 创建专用数据库用户（不使用root）
   - [ ] 启用SSL/TLS加密连接
   - [ ] 配置防火墙规则限制数据库访问
   - [ ] 设置数据库备份策略
   - [ ] 配置日志审计

3. **📝 配置建议**

**创建专用数据库用户**：
```sql
-- 创建CRM专用用户
CREATE USER 'crm_app'@'localhost' IDENTIFIED BY 'YourStrongAppPassword!';

-- 授予必要权限
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, INDEX ON crm_system.* TO 'crm_app'@'localhost';
FLUSH PRIVILEGES;

-- 更新.env配置
DB_USER=crm_app
DB_PASSWORD=YourStrongAppPassword!
```

**启用MySQL SSL**：
```ini
# my.ini 或 my.cnf
[mysqld]
require_secure_transport=ON
ssl-ca=/path/to/ca.pem
ssl-cert=/path/to/server-cert.pem
ssl-key=/path/to/server-key.pem
```

---

## 🛠️ 故障排除

### 问题1：Access denied for user 'root'@'localhost'

**原因**：MySQL密码未更新或错误

**解决方案**：
1. 确认MySQL服务运行中：`net start mysql`
2. 使用旧密码登录并更新：见步骤1
3. 或重置root密码：见步骤1方法B

### 问题2：Unknown database 'crm_system'

**解决方案**：
```sql
mysql -u root -p6vp28EtUeX9Mo9Y7NoeoMg -e "CREATE DATABASE IF NOT EXISTS crm_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
```

### 问题3：Alembic命令找不到

**解决方案**：
```bash
# 确保在虚拟环境中
d:\ys\crrm\.venv\Scripts\activate

# 或使用完整路径
d:\ys\crrm\.venv\Scripts\python.exe -m alembic <command>
```

### 问题4：迁移失败 - Table already exists

**解决方案**：
```bash
# 标记当前版本为最新（谨慎使用）
d:\ys\crrm\.venv\Scripts\python.exe -m alembic stamp head

# 或者回滚重新执行
d:\ys\crrm\.venv\Scripts\python.exe -m alembic downgrade base
d:\ys\crrm\.venv\Scripts\python.exe -m alembic upgrade head
```

---

## 📋 检查清单

### 上线前必查项
- [ ] MySQL root密码已更新为强密码
- [ ] 数据库迁移已成功执行到最新版本
- [ ] 数据库连接测试通过
- [ ] .env文件权限设置为600（仅所有者可读写）
- [ ] .env文件已添加到.gitignore
- [ ] 生产环境SECRET_KEY已更换（不同于开发环境）
- [ ] DEBUG=False（生产环境）
- [ ] ALLOWED_HOSTS已限制为实际域名
- [ ] 数据库备份计划已配置
- [ ] 日志监控已启用

### 开发环境检查项
- [x] 虚拟环境已创建
- [x] 所有依赖已安装
- [x] Alembic已安装
- [x] .env配置已更新
- [ ] 数据库密码已同步到MySQL
- [ ] 迁移已执行

---

## 📞 下一步操作

1. **立即执行**：按照上述步骤1更新MySQL密码
2. **然后执行**：步骤2运行数据库迁移
3. **最后验证**：步骤3测试连接
4. **继续开发**：补充竞争对手管理前端页面等后续任务

---

## 📝 修改日志

| 时间 | 操作 | 文件 | 说明 |
|------|------|------|------|
| 2025-05-09 | 更新 | .env | SECRET_KEY + DB_PASSWORD |
| 2025-05-09 | 更新 | alembic.ini | 同步DB密码 |
| 2025-09-09 | 更新 | app/core/config.py | 添加ENVIRONMENT字段 |
| 2025-05-09 | 新增 | check_db_connection.py | 数据库连接检测脚本 |
| 2025-05-09 | 安装 | requirements.txt | 所有依赖+Alembic |

---

**注意**：此文档应在完成MySQL密码更新和数据库迁移后标记为"已完成"。