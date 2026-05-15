"""
智能编码生成服务
支持自定义规则生成各种业务编码
"""

from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_
import threading

from app.models.code_rule import CodeRuleConfig, CodeSequence, DEFAULT_CODE_RULES
from app.utils.logger import get_logger

logger = get_logger(__name__)

_lock = threading.Lock()


class CodeGenerator:
    """
    智能编码生成器

    支持的格式变量：
    - {YYYY}: 4位年份
    - {YY}: 2位年份
    - {MM}: 月份
    - {DD}: 日期
    - {SEQ}: 流水号（自动补零）
    - {PREFIX}: 自定义前缀
    - {SUFFIX}: 自定义后缀

    示例格式：
    - "C{YYYY}{MM}{DD}{SEQ}" -> C202605091001
    - "CU-{YY}{MM}-{SEQ}" -> CU-2605-0012
    - "O{YYYY}{SEQ}" -> O20260012
    """

    @staticmethod
    def generate(
        db: Session,
        business_type: str,
        custom_format: Optional[str] = None
    ) -> str:
        """
        生成编码

        Args:
            db: 数据库会话
            business_type: 业务类型
            custom_format: 自定义格式，优先级高于配置

        Returns:
            生成的编码字符串
        """
        with _lock:
            now = datetime.now()

            if custom_format:
                return CodeGenerator._generate_from_format(db, business_type, custom_format, now)

            rule = db.query(CodeRuleConfig).filter(
                CodeRuleConfig.business_type == business_type,
                CodeRuleConfig.is_enabled == 1
            ).first()

            if not rule:
                rule_data = next((r for r in DEFAULT_CODE_RULES if r["business_type"] == business_type), None)
                if not rule_data:
                    logger.warning(f"未找到编码规则: {business_type}，使用默认格式")
                    return f"{business_type.upper()}{now.strftime('%Y%m%d%H%M%S')}"

                rule = CodeRuleConfig(**rule_data)
                db.add(rule)
                db.commit()

            return CodeGenerator._generate_from_rule(db, rule, now)

    @staticmethod
    def _generate_from_format(
        db: Session,
        business_type: str,
        format_str: str,
        now: datetime
    ) -> str:
        """从自定义格式生成编码"""
        sequence = CodeGenerator._get_next_sequence(db, business_type, now)

        code = format_str
        code = code.replace("{YYYY}", now.strftime("%Y"))
        code = code.replace("{YY}", now.strftime("%y"))
        code = code.replace("{MM}", now.strftime("%m"))
        code = code.replace("{DD}", now.strftime("%d"))
        code = code.replace("{HH}", now.strftime("%H"))
        code = code.replace("{SEQ}", str(sequence).zfill(4))

        CodeGenerator._update_sequence(db, business_type, sequence, now)
        return code

    @staticmethod
    def _generate_from_rule(
        db: Session,
        rule: CodeRuleConfig,
        now: datetime
    ) -> str:
        """从配置规则生成编码"""
        business_type = rule.business_type
        sequence = CodeGenerator._get_next_sequence(db, business_type, now, rule.reset_type, rule.last_reset_date)

        date_str = CodeGenerator._format_date(now, rule.date_format)
        seq_str = str(sequence).zfill(rule.sequence_length)
        separator = rule.separator or ""

        parts = []
        if rule.prefix:
            parts.append(rule.prefix)
        parts.append(date_str)
        parts.append(seq_str)
        if rule.suffix:
            parts.append(rule.suffix)

        code = separator.join(parts)

        CodeGenerator._update_sequence(db, business_type, sequence, now)
        rule.last_reset_date = now.strftime("%Y-%m-%d")
        db.commit()

        return code

    @staticmethod
    def _get_next_sequence(
        db: Session,
        business_type: str,
        now: datetime,
        reset_type: str = "yearly",
        last_reset_date: Optional[str] = None
    ) -> int:
        """获取下一个序号"""
        should_reset = CodeGenerator._should_reset(now, reset_type, last_reset_date)

        sequence_record = db.query(CodeSequence).filter(
            CodeSequence.business_type == business_type
        ).first()

        if not sequence_record:
            sequence_record = CodeSequence(
                business_type=business_type,
                current_sequence=0,
                year=now.year,
                month=now.month,
                quarter=(now.month - 1) // 3 + 1
            )
            db.add(sequence_record)
            db.flush()

        if should_reset:
            sequence_record.current_sequence = 0
            sequence_record.year = now.year
            sequence_record.month = now.month
            sequence_record.quarter = (now.month - 1) // 3 + 1

        sequence_record.current_sequence += 1
        return sequence_record.current_sequence

    @staticmethod
    def _should_reset(
        now: datetime,
        reset_type: str,
        last_reset_date: Optional[str]
    ) -> bool:
        """判断是否应该重置序号"""
        if not last_reset_date:
            return True

        try:
            last_date = datetime.strptime(last_reset_date, "%Y-%m-%d")

            if reset_type == "yearly":
                return now.year > last_date.year
            elif reset_type == "quarterly":
                current_quarter = (now.month - 1) // 3 + 1
                last_quarter = (last_date.month - 1) // 3 + 1
                return now.year > last_date.year or (now.year == last_date.year and current_quarter > last_quarter)
            elif reset_type == "monthly":
                return now.year > last_date.year or (now.year == last_date.year and now.month > last_date.month)
            elif reset_type == "daily":
                return now.date() > last_date.date()
            else:
                return False
        except:
            return True

    @staticmethod
    def _format_date(now: datetime, date_format: str) -> str:
        """格式化日期字符串"""
        format_map = {
            "YYYYMMDD": now.strftime("%Y%m%d"),
            "YYYYMM": now.strftime("%Y%m"),
            "YYYY": now.strftime("%Y"),
            "YYMM": now.strftime("%y%m"),
            "YYMMDD": now.strftime("%y%m%d"),
            "YYYYMMDDHH": now.strftime("%Y%m%d%H"),
        }
        return format_map.get(date_format, now.strftime("%Y%m%d"))

    @staticmethod
    def _update_sequence(
        db: Session,
        business_type: str,
        sequence: int,
        now: datetime
    ):
        """更新序号记录"""
        sequence_record = db.query(CodeSequence).filter(
            CodeSequence.business_type == business_type
        ).first()

        if sequence_record:
            sequence_record.current_sequence = sequence
            sequence_record.year = now.year
            sequence_record.month = now.month
            sequence_record.quarter = (now.month - 1) // 3 + 1

            # 直接构造last_code，避免递归调用
            rule = db.query(CodeRuleConfig).filter(
                CodeRuleConfig.business_type == business_type
            ).first()

            if rule:
                date_str = CodeGenerator._format_date(now, rule.date_format)
                seq_str = str(sequence).zfill(rule.sequence_length)
                separator = rule.separator or ""

                parts = []
                if rule.prefix:
                    parts.append(rule.prefix)
                parts.append(date_str)
                parts.append(seq_str)
                if rule.suffix:
                    parts.append(rule.suffix)

                sequence_record.last_code = separator.join(parts)
            else:
                # 如果没有规则配置，使用默认格式
                sequence_record.last_code = f"{business_type.upper()[:2]}{now.strftime('%Y%m%d')}{str(sequence).zfill(4)}"

            sequence_record.updated_at = now

    @staticmethod
    def preview(
        db: Session,
        business_type: str,
        format_str: Optional[str] = None
    ) -> str:
        """预览下一个将生成的编码"""
        rule = None
        if not format_str:
            rule = db.query(CodeRuleConfig).filter(
                CodeRuleConfig.business_type == business_type,
                CodeRuleConfig.is_enabled == 1
            ).first()

        now = datetime.now()
        if format_str:
            next_seq = CodeGenerator._get_next_sequence(db, business_type, now)
            preview_code = format_str
            preview_code = preview_code.replace("{YYYY}", now.strftime("%Y"))
            preview_code = preview_code.replace("{YY}", now.strftime("%y"))
            preview_code = preview_code.replace("{MM}", now.strftime("%m"))
            preview_code = preview_code.replace("{DD}", now.strftime("%d"))
            preview_code = preview_code.replace("{HH}", now.strftime("%H"))
            preview_code = preview_code.replace("{SEQ}", str(next_seq).zfill(4))
            return preview_code
        elif rule:
            next_seq = CodeGenerator._get_next_sequence(db, business_type, now, rule.reset_type, rule.last_reset_date)
            date_str = CodeGenerator._format_date(now, rule.date_format)
            seq_str = str(next_seq).zfill(rule.sequence_length)
            separator = rule.separator or ""

            parts = []
            if rule.prefix:
                parts.append(rule.prefix)
            parts.append(date_str)
            parts.append(seq_str)
            if rule.suffix:
                parts.append(rule.suffix)

            return separator.join(parts)
        else:
            return f"{business_type.upper()}{now.strftime('%Y%m%d')}0001"


def init_code_rules(db: Session):
    """初始化默认编码规则"""
    existing_types = {r.business_type for r in db.query(CodeRuleConfig.business_type).all()}

    for rule_data in DEFAULT_CODE_RULES:
        if rule_data["business_type"] not in existing_types:
            rule = CodeRuleConfig(**rule_data)
            db.add(rule)

    db.commit()
    logger.info(f"初始化了 {len(DEFAULT_CODE_RULES)} 个编码规则")
