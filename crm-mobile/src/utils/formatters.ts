import dayjs from 'dayjs';
import relativeTime from 'dayjs/plugin/relativeTime';
import 'dayjs/locale/zh-cn';

dayjs.extend(relativeTime);
dayjs.locale('zh-cn');

export function formatCurrency(amount: number | null | undefined): string {
  if (amount == null) return '¥0';
  return new Intl.NumberFormat('zh-CN', {
    style: 'currency',
    currency: 'CNY',
    minimumFractionDigits: 0,
    maximumFractionDigits: 2,
  }).format(amount);
}

export function formatDate(date: Date | string | number, format = 'YYYY-MM-DD'): string {
  if (!date) return '-';
  return dayjs(date).format(format);
}

export function formatDateTime(date: Date | string | number): string {
  if (!date) return '-';
  return dayjs(date).format('YYYY-MM-DD HH:mm');
}

export function formatRelativeTime(date: Date | string | number): string {
  if (!date) return '-';
  return dayjs(date).fromNow();
}

export function formatPercent(value: number, decimals = 1): string {
  return `${(value * 100).toFixed(decimals)}%`;
}

export function formatPhone(phone: string): string {
  if (!phone) return '-';
  if (phone.length === 11) {
    return phone.replace(/(\d{3})(\d{4})(\d{4})/, '$1****$3');
  }
  return phone;
}

export function formatStage(stage: string): string {
  const stageMap: Record<string, string> = {
    'discovery': '需求确认',
    'proposal': '方案报价',
    'negotiation': '谈判审核',
    'won': '已赢单',
    'lost': '已输单',
  };
  return stageMap[stage] || stage;
}

export function formatLevel(level: string): string {
  const levelMap: Record<string, string> = {
    'A': 'A 级客户',
    'B': 'B 级客户',
    'C': 'C 级客户',
    'D': 'D 级客户',
  };
  return levelMap[level] || level;
}

export function formatSource(source: string): string {
  const sourceMap: Record<string, string> = {
    'online': '网络推广',
    'exhibition': '展会',
    'referral': '转介绍',
    'direct': '主动开发',
  };
  return sourceMap[source] || source;
}

export function truncate(text: string, maxLength = 20): string {
  if (!text) return '-';
  if (text.length <= maxLength) return text;
  return text.slice(0, maxLength) + '...';
}
