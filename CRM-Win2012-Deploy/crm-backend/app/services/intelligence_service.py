"""
CRM智能化业务服务
提供AI赢率预测、智能定价、客户健康度分析、流失预测等高级功能
"""

import math
from datetime import datetime, timedelta, date
from decimal import Decimal
from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_, case


class OpportunityIntelligenceService:
    """商机智能分析服务"""
    
    # 商机阶段配置（包含标准概率）
    STAGE_CONFIG = {
        '初步接触': {'probability': 10, 'avg_days': 7},
        '需求确认': {'probability': 30, 'avg_days': 14},
        '方案报价': {'probability': 50, 'avg_days': 21},
        '商务谈判': {'probability': 70, 'avg_days': 30},
        '合同审核': {'probability': 85, 'avg_days': 14},
        '赢单': {'probability': 100, 'avg_days': 0},
        '输单': {'probability': 0, 'avg_days': 0}
    }
    
    @classmethod
    def calculate_ai_win_score(cls, db: Session, opportunity) -> int:
        """
        AI赢率预测 - 基于多维度因素计算
        
        考虑因素：
        1. 阶段基础分 (30%)
        2. 客户互动频率 (20%)
        3. 预算确认状态 (15%)
        4. 决策人支持度 (15%)
        5. 竞争对手情况 (10%)
        6. 时间紧迫度 (10%)
        
        返回：0-100的赢率得分
        """
        base_score = 50  # 基础分
        
        try:
            # 1. 阶段基础分 (权重30%)
            stage_info = cls.STAGE_CONFIG.get(opportunity.stage, {})
            stage_score = stage_info.get('probability', 50)
            base_score += (stage_score - 50) * 0.3
            
            # 2. 互动频率 (权重20%)
            if hasattr(opportunity, 'total_activities') and opportunity.total_activities:
                activity_bonus = min(opportunity.total_activities * 2, 20)  # 每次活动+2分，最高+20
                base_score += activity_bonus * 0.2
            
            # 3. 预算确认 (权重15%)
            if hasattr(opportunity, 'budget_confirmed') and opportunity.budget_confirmed == 1:
                base_score += 15 * 0.15  # 已确认预算 +15%
            
            # 4. 决策链分析 (权重15%)
            decision_makers = []
            if hasattr(opportunity, 'decision_makers'):
                decision_makers = opportunity.decision_makers
            
            if decision_makers:
                supporters = sum(1 for dm in decision_makers if dm.attitude == 'supporter')
                total = len(decision_makers)
                if total > 0:
                    support_ratio = supporters / total
                    if support_ratio >= 0.8:
                        base_score += 15 * 0.15  # 高度支持
                    elif support_ratio >= 0.5:
                        base_score += 8 * 0.15   # 中度支持
                    else:
                        base_score -= 5 * 0.15   # 支持度低扣分
            
            # 5. 竞争对手分析 (权重10%)
            competitors = []
            if hasattr(opportunity, 'competitors'):
                competitors = opportunity.competitors
            
            if not competitors:
                base_score += 10 * 0.10  # 无竞争对手 +10%
            elif len(competitors) == 1:
                avg_win_rate = sum(c.win_probability_vs_competitor or 50 for c in competitors) / len(competitors)
                base_score += ((avg_win_rate - 50) / 100) * 10 * 0.10
            else:
                base_score -= 5 * 0.10  # 多个竞争对手 -5%
            
            # 6. 时间紧迫度 (权重10%)
            if opportunity.expected_close_date:
                days_to_close = (opportunity.expected_close_date - date.today()).days
                if 0 < days_to_close <= 30:
                    base_score += 5 * 0.10   # 即将到期有压力但还有机会
                elif days_to_close <= 0:
                    base_score -= 10 * 0.10  # 已过期大幅扣分
                elif days_to_close > 90:
                    base_score -= 3 * 0.10    # 太久远可能不急
            
            # 最终得分限制在0-100之间
            final_score = max(0, min(100, int(base_score)))
            
            return final_score
            
        except Exception as e:
            print(f"AI赢率计算异常: {e}")
            return stage_score if 'stage_score' in locals() else 50
    
    @classmethod
    def assess_risk_level(cls, score: int) -> str:
        """根据评分确定风险等级"""
        if score >= 80:
            return "low"
        elif score >= 60:
            return "medium"
        elif score >= 40:
            return "high"
        else:
            return "critical"
    
    @classmethod
    def calculate_health_score(cls, db: Session, opportunity) -> int:
        """
        计算商机健康度
        
        综合考虑：
        - 阶段停留时间是否过长
        - 最近跟进时间
        - 活动密度
        - 产品明细完整性
        """
        health = 80  # 初始健康度
        
        try:
            # 阶段停留时间检查
            if hasattr(opportunity, 'days_in_stage') and opportunity.days_in_stage:
                stage_info = cls.STAGE_CONFIG.get(opportunity.stage, {})
                avg_days = stage_info.get('avg_days', 30)
                
                if opportunity.days_in_stage > avg_days * 2:
                    health -= 20  # 停留太久了
                elif opportunity.days_in_stage > avg_days * 1.5:
                    health -= 10  # 开始偏长
            
            # 最近跟进检查
            if hasattr(opportunity, 'last_activity_date') and opportunity.last_activity_date:
                days_since_last = (datetime.now().date() - opportunity.last_activity_date.date()).days
                if days_since_last > 14:
                    health -= 15  # 两周没跟进
                elif days_since_last > 7:
                    health -= 8   # 一周没跟进
            else:
                health -= 20  # 从未跟进
            
            # 下次跟进计划检查
            if not hasattr(opportunity, 'next_activity_date') or not opportunity.next_activity_date:
                health -= 10  # 无下一步计划
            
            # 产品明细完整性
            products = []
            if hasattr(opportunity, 'products'):
                products = opportunity.products
            
            if not products:
                health -= 15  # 无产品明细
            
            return max(0, min(100, health))
            
        except Exception as e:
            print(f"健康度计算异常: {e}")
            return health


class QuotationPricingService:
    """报价智能定价服务"""
    
    @classmethod
    def generate_smart_pricing(
        cls,
        db: Session,
        customer_id: int,
        product_items: List[Dict],
        discount_type: str = "standard"
    ) -> Dict:
        """
        智能定价建议
        
        Args:
            db: 数据库会话
            customer_id: 客户ID
            product_items: 产品列表 [{'product_id': x, 'quantity': n}, ...]
            discount_type: standard/vip/strategic/clearance
            
        Returns:
            定价建议字典
        """
        result = {
            'items': [],
            'subtotal': Decimal('0'),
            'suggested_discount': 1.0,
            'suggested_final_amount': Decimal('0'),
            'profit_margin': 0,
            'reasoning': [],
            'similar_deals': []
        }
        
        try:
            from app.models import Customer, Product, Contract, QuotationItem
            
            # 获取客户信息
            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            
            for item in product_items:
                product = db.query(Product).filter(Product.id == item['product_id']).first()
                if not product:
                    continue
                
                quantity = item.get('quantity', 1)
                unit_price = product.sale_price or Decimal('0')
                cost_price = product.cost_price or Decimal('0')
                
                # 计算小计
                subtotal_line = unit_price * quantity
                
                # 根据客户等级和产品类型调整折扣
                base_discount = 1.0
                
                # 客户等级折扣
                if customer and customer.level == 'A':
                    base_discount *= 0.95  # A级客户95折
                elif customer and customer.level == 'B':
                    base_discount *= 0.97  # B级客户97折
                
                # 批量购买折扣
                if quantity >= 10:
                    base_discount *= 0.92
                elif quantity >= 5:
                    base_discount *= 0.95
                
                # 特殊折扣类型调整
                if discount_type == 'vip':
                    base_discount *= 0.90
                elif discount_type == 'strategic':
                    base_discount *= 0.85
                elif discount_type == 'clearance':
                    base_discount *= 0.80
                
                line_total = subtotal_line * base_discount
                line_profit = (unit_price - cost_price) * quantity * base_discount
                
                result['items'].append({
                    'product_id': product.id,
                    'product_name': product.name,
                    'quantity': quantity,
                    'unit_price': unit_price,
                    'base_discount': base_discount,
                    'subtotal': subtotal_line,
                    'line_total': line_total,
                    'cost_price': cost_price,
                    'estimated_profit': line_profit
                })
                
                result['subtotal'] += subtotal_line
                result['suggested_final_amount'] += line_total
            
            # 计算总利润率
            total_cost = sum(item['cost_price'] * item['quantity'] for item in result['items'])
            if result['suggested_final_amount'] > 0:
                result['profit_margin'] = float(
                    (result['suggested_final_amount'] - total_cost) / result['suggested_final_amount'] * 100
                )
            
            # 生成定价理由
            if customer:
                result['reasoning'].append(f"客户等级: {customer.level or '未知'}")
            
            result['reasoning'].append(f"产品数量: {len(product_items)}项")
            result['reasoning'].append(f"折扣类型: {discount_type}")
            
            if result['profit_margin'] < 15:
                result['reasoning'].append("⚠️ 利润率偏低，建议适当提高价格或减少折扣")
            elif result['profit_margin'] > 40:
                result['reasoning'].append("💰 利润率较高，可考虑给予更多优惠以促成交易")
            
            # 查找相似历史报价
            similar_quotations = db.query(QuotationItem)\
                .join(Quotation)\
                .filter(Quotation.customer_id == customer_id)\
                .limit(5).all()
            
            for q_item in similar_quotations:
                result['similar_deals'].append({
                    'product_name': q_item.product_name,
                    'unit_price': float(q_item.unit_price),
                    'quantity': q_item.quantity
                })
            
            return result
            
        except Exception as e:
            print(f"智能定价计算异常: {e}")
            return result


class CustomerHealthAnalyzer:
    """客户健康度分析器"""
    
    @classmethod
    def calculate_health_score(cls, db: Session, customer_id: int) -> Dict:
        """
        计算客户综合健康度
        
        分析维度：
        1. 互动参与度 (25%)
        2. 满意度 (20%)
        3. 使用活跃度 (20%)
        4. 付款健康度 (20%)
        5. 工单情况 (15%)
        """
        scores = {}
        
        try:
            from app.models import (
                Customer, FollowUp, FollowUpSurvey, 
                Contract, ContractPaymentPlan, Renewal
            )
            
            # 1. 互动参与度评分
            followups = db.query(FollowUp).filter(
                FollowUp.customer_id == customer_id
            ).all()
            
            recent_30_days = datetime.now() - timedelta(days=30)
            recent_followups = [f for f in followups if f.follow_time and f.follow_time >= recent_30_days]
            
            engagement_score = min(len(recent_followups) * 10, 100)  # 每次+10分
            if len(recent_followups) == 0 and followups:
                engagement_score = max(0, 100 - (datetime.now() - followups[-1].follow_time).days)
            scores['engagement'] = engagement_score
            
            # 2. 满意度评分（基于最近回访调查）
            surveys = db.query(FollowUpSurvey).join(FollowUp).filter(
                FollowUp.customer_id == customer_id
            ).order_by(FollowUpSurvey.create_time.desc()).limit(5).all()
            
            if surveys:
                satisfaction_score = sum(s.overall_satisfaction or 3 for s in surveys) / len(surveys) * 20
            else:
                satisfaction_score = 70  # 默认中等
            scores['satisfaction'] = satisfaction_score
            
            # 3. 合同活跃度
            contracts = db.query(Contract).filter(
                Contract.customer_id == customer_id,
                Contract.status == 1  # 执行中
            ).all()
            
            active_contracts_value = sum(c.total_amount or 0 for c in contracts)
            usage_score = min(active_contracts_value / 10000 * 20, 100)  # 简化计算
            usage_score = max(usage_score, 50 if contracts else 20)
            scores['usage'] = usage_score
            
            # 4. 付款健康度
            payment_plans = db.query(ContractPaymentPlan).join(Contract).filter(
                Contract.customer_id == customer_id,
                ContractPaymentPlan.status.in_([0, 3])  # 未付或逾期
            ).all()
            
            overdue_count = sum(1 for p in payment_plans if p.status == 3)
            payment_health = max(0, 100 - overdue_count * 20)
            scores['payment'] = payment_health
            
            # 5. 综合评分
            overall = (
                scores['engagement'] * 0.25 +
                scores['satisfaction'] * 0.20 +
                scores['usage'] * 0.20 +
                scores['payment'] * 0.20 +
                80 * 0.15  # 工单暂给默认分
            )
            scores['overall'] = round(overall)
            
            # 等级评定
            if overall >= 85:
                grade = 'A'
            elif overall >= 70:
                grade = 'B'
            elif overall >= 55:
                grade = 'C'
            elif overall >= 40:
                grade = 'D'
            else:
                grade = 'F'
            scores['grade'] = grade
            
            # 流失风险评估
            churn_risk = cls._assess_churn_risk(scores)
            scores['churn_risk'] = churn_risk
            
            # 建议
            recommendations = cls._generate_recommendations(scores)
            scores['recommendations'] = recommendations
            
            return scores
            
        except Exception as e:
            print(f"健康度分析异常: {e}")
            return {'overall': 70, 'grade': 'C', 'error': str(e)}
    
    @classmethod
    def _assess_churn_risk(cls, scores: Dict) -> str:
        """评估流失风险"""
        risk_indicators = 0
        
        if scores.get('engagement', 70) < 40:
            risk_indicators += 2
        elif scores.get('engagement', 70) < 60:
            risk_indicators += 1
            
        if scores.get('satisfaction', 70) < 50:
            risk_indicators += 2
        elif scores.get('satisfaction', 70) < 65:
            risk_indicators += 1
            
        if scores.get('payment', 80) < 60:
            risk_indicators += 2
        elif scores.get('payment', 80) < 75:
            risk_indicators += 1
        
        if risk_indicators >= 4:
            return 'critical'
        elif risk_indicators >= 2:
            return 'high'
        elif risk_indicators >= 1:
            return 'medium'
        else:
            return 'low'
    
    @classmethod
    def _generate_recommendations(cls, scores: Dict) -> List[str]:
        """生成行动建议"""
        recommendations = []
        
        if scores.get('engagement', 70) < 50:
            recommendations.append("📞 建议立即安排客户回访，了解近期状况")
        
        if scores.get('satisfaction', 70) < 60:
            recommendations.append("⚠️ 客户满意度偏低，需要关注并解决历史问题")
        
        if scores.get('payment', 80) < 70:
            recommendations.append("💰 存在逾期款项，需加强催收和沟通")
        
        if scores.get('usage', 70) < 50:
            recommendations.append("📊 产品使用率低，考虑提供培训或功能介绍")
        
        if scores.get('overall', 70) >= 85:
            recommendations.append("🌟 客户健康状况良好，适合进行增购推荐")
        
        if not recommendations:
            recommendations.append("✅ 客户状况良好，继续保持定期联系")
        
        return recommendations


class ChurnPredictionService:
    """客户流失预测服务"""
    
    @classmethod
    def predict_churn_risk(cls, db: Session, customer_id: int) -> Dict:
        """
        预测客户流失风险
        
        预测因子：
        1. 合同到期时间
        2. 近期续费谈判情况
        3. 回访中发现的问题
        4. 付款延迟情况
        5. 使用活跃度下降趋势
        """
        prediction = {
            'churn_probability': 0,
            'risk_level': 'low',
            'risk_factors': [],
            'recommended_actions': [],
            'predicted_churn_date': None
        }
        
        try:
            from app.models import (
                Customer, Contract, Renewal, FollowUp, 
                FollowUpProblem, ContractPaymentPlan
            )
            
            risk_score = 0
            factors = []
            
            # 1. 合同即将到期且无续费意向
            upcoming_expiry = date.today() + timedelta(days=90)
            expiring_contracts = db.query(Contract).filter(
                Contract.customer_id == customer_id,
                Contract.end_date.isnot(None),
                Contract.end_date <= upcoming_expiry,
                Contract.status == 1
            ).all()
            
            for contract in expiring_contracts:
                days_left = (contract.end_date - date.today()).days
                renewal = db.query(Renewal).filter(
                    Renewal.contract_id == contract.id
                ).first()
                
                if not renewal and days_left <= 60:
                    risk_score += 30
                    factors.append(f"🔴 合同{contract.contract_no}将在{days_left}天后到期，尚未启动续费")
                elif renewal and renewal.status == 0:
                    risk_score += 15
                    factors.append(f"🟡 合同{contract.contract_no}续费进展缓慢")
            
            # 2. 回访发现严重问题
            recent_problems = db.query(FollowUpProblem).join(FollowUp).filter(
                FollowUp.customer_id == customer_id,
                FollowUpProblem.severity.in_(['high', 'critical']),
                FollowUpProblem.status.in_([0, 1])
            ).all()
            
            if recent_problems:
                risk_score += len(recent_problems) * 10
                factors.append(f"⚠️ 存在{len(recent_problems)}个未解决的严重问题")
            
            # 3. 付款逾期
            overdue_payments = db.query(ContractPaymentPlan).join(Contract).filter(
                Contract.customer_id == customer_id,
                ContractPaymentPlan.status == 3
            ).count()
            
            if overdue_payments > 0:
                risk_score += overdue_payments * 15
                factors.append(f"💸 有{overdue_payments}笔款项逾期未付")
            
            # 4. 计算流失概率 (简化模型)
            churn_prob = min(risk_score, 100)
            prediction['churn_probability'] = churn_prob
            
            # 风险等级
            if churn_prob >= 70:
                prediction['risk_level'] = 'critical'
            elif churn_prob >= 50:
                prediction['risk_level'] = 'high'
            elif churn_prob >= 30:
                prediction['risk_level'] = 'medium'
            else:
                prediction['risk_level'] = 'low'
            
            prediction['risk_factors'] = factors
            
            # 推荐行动
            if churn_prob >= 50:
                prediction['recommended_actions'].append("🚨 高风险！建议立即安排高层对话")
                prediction['recommended_actions'].append("📋 准备特别优惠方案")
                prediction['recommended_actions'].append("🔍 全面排查客户不满原因")
            elif churn_prob >= 30:
                prediction['recommended_actions'].append("⚠️ 中等风险，建议加强关注")
                prediction['recommended_actions'].append("📞 安排专项回访")
            
            # 预测流失日期（如果有即将到期的合同）
            if expiring_contracts:
                earliest_expiry = min(c.end_date for c in expiring_contracts)
                prediction['predicted_churn_date'] = earliest_expiry
            
            return prediction
            
        except Exception as e:
            print(f"流失预测异常: {e}")
            return prediction


class LTVCalculator:
    """客户生命周期价值(LTV)计算器"""
    
    @classmethod
    def calculate_ltv(cls, db: Session, customer_id: int) -> Dict:
        """
        计算客户LTV
        
        包含：
        - 历史价值
        - 当前价值
        - 预测未来价值
        - 客户分级
        """
        ltv_data = {
            'historical': {},
            'current': {},
            'projected': {},
            'tier': 'bronze',
            'recommendations': []
        }
        
        try:
            from app.models import Customer, Contract, Opportunity
            
            customer = db.query(Customer).filter(Customer.id == customer_id).first()
            if not customer:
                return ltv_data
            
            # 1. 历史价值统计
            all_contracts = db.query(Contract).filter(
                Contract.customer_id == customer_id,
                Contract.status.in_([2, 3])  # 已完成或已终止
            ).all()
            
            ltv_data['historical'] = {
                'total_contracts': len(all_contracts),
                'total_revenue': sum(c.total_amount or 0 for c in all_contracts),
                'first_contract_date': min((c.start_date for c in all_contracts if c.start_date), default=None),
                'avg_contract_value': (
                    sum(c.total_amount or 0 for c in all_contracts) / len(all_contracts)
                    if all_contracts else 0
                ),
                'relationship_years': 0
            }
            
            if ltv_data['historical']['first_contract_date']:
                years = (date.today() - ltv_data['historical']['first_contract_date']).days / 365.25
                ltv_data['historical']['relationship_years'] = round(years, 1)
            
            # 2. 当前价值
            active_contracts = db.query(Contract).filter(
                Contract.customer_id == customer_id,
                Contract.status == 1  # 执行中
            ).all()
            
            pipeline_opportunities = db.query(Opportunity).filter(
                Opportunity.customer_id == customer_id,
                Opportunity.status == 0  # 进行中
            ).all()
            
            ltv_data['current'] = {
                'active_contract_count': len(active_contracts),
                'active_contract_value': sum(c.total_amount or 0 for c in active_contracts),
                'pipeline_value': sum(o.amount or 0 for o in pipeline_opportunities),
                'current_ltv': (
                    sum(c.total_amount or 0 for c in active_contracts) +
                    sum(o.amount or 0 for o in pipeline_opportunities)
                )
            }
            
            # 3. 预测价值
            avg_annual_value = ltv_data['historical']['avg_contract_value']
            if avg_annual_value == 0:
                avg_annual_value = ltv_data['current']['active_contract_value'] or 50000
            
            retention_rate = 0.85  # 假设85%留存率
            years_projection = 3
            
            projected_12m = avg_annual_value * retention_rate
            projected_36m = sum(avg_annual_value * (retention_rate ** i) for i in range(years_projection))
            
            ltv_data['projected'] = {
                '12_month_revenue': projected_12m,
                '36_month_revenue': projected_36m,
                'lifetime_revenue': projected_36m * 2,  # 简化假设6年生命周期
                'ltv_12_month': projected_12m,
                'ltv_36_month': projected_36m,
                'ltv_lifetime': projected_36m * 2
            }
            
            # 4. 客户分级
            total_ltv = ltv_data['current']['current_ltv'] + ltv_data['projected']['ltv_12_month']
            if total_ltv >= 500000:
                tier = 'platinum'
            elif total_ltv >= 200000:
                tier = 'gold'
            elif total_ltv >= 50000:
                tier = 'silver'
            else:
                tier = 'bronze'
            
            ltv_data['tier'] = tier
            
            # 5. 建议
            if tier == 'platinum' or tier == 'gold':
                ltv_data['recommendations'].append("👑 VIP客户，建议提供专属客户经理")
                ltv_data['recommendations'].append("🎯 可考虑定制化服务和优先支持")
            elif tier == 'silver':
                ltv_data['recommendations'].append("📈 有潜力提升为金牌客户，建议主动挖掘需求")
            else:
                ltv_data['recommendations'].append("💡 建议通过增值服务提升客户价值")
            
            return ltv_data
            
        except Exception as e:
            print(f"LTV计算异常: {e}")
            return ltv_data


# 导出所有服务
__all__ = [
    'OpportunityIntelligenceService',
    'QuotationPricingService',
    'CustomerHealthAnalyzer',
    'ChurnPredictionService',
    'LTVCalculator'
]
