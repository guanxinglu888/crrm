export type CustomerLevel = 'A' | 'B' | 'C' | 'D';
export type CustomerStatus = 'active' | 'inactive' | 'sea_pool';

export interface Customer {
  id: number;
  name: string;
  company: string;
  phone: string;
  level: CustomerLevel;
  status: CustomerStatus;
  owner_name?: string;
  owner_id?: number;
  last_followup_time?: string;
  opportunity_count?: number;
  total_amount?: number;
  update_time: string;
  avatar?: string;
  email?: string;
  address?: string;
  source?: string;
  remark?: string;
  created_at?: string;
}

export interface CustomerListItem {
  id: number;
  name: string;
  company: string;
  phone: string;
  level: CustomerLevel;
  status: CustomerStatus;
  owner_name: string;
  last_followup_time?: string;
  opportunity_count: number;
  total_amount: number;
  update_time: string;
  avatar?: string;
}

export interface CreateCustomerRequest {
  name: string;
  company: string;
  phone: string;
  level?: CustomerLevel;
  email?: string;
  address?: string;
  source?: string;
  remark?: string;
}
