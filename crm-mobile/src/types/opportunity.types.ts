export type OpportunityStage = 'discovery' | 'proposal' | 'negotiation' | 'won' | 'lost';
export type OpportunityStatus = 'active' | 'paused' | 'closed';

export interface Opportunity {
  id: number;
  name: string;
  amount: number;
  stage: OpportunityStage;
  status: OpportunityStatus;
  probability: number;
  customer_id: number;
  customer_name: string;
  expected_close_date: string;
  source?: string;
  description?: string;
  owner_id: number;
  owner_name: string;
  created_at: string;
  updated_at: string;
  followup_count?: number;
}

export interface OpportunityListItem {
  id: number;
  name: string;
  amount: number;
  stage: OpportunityStage;
  probability: number;
  customer_id: number;
  customer_name: string;
  expected_close_date: string;
  status: OpportunityStatus;
  updated_at: string;
}

export interface CreateOpportunityRequest {
  name: string;
  amount: number;
  stage: OpportunityStage;
  customer_id: number;
  expected_close_date: string;
  source?: string;
  description?: string;
  probability?: number;
}

export interface UpdateOpportunityRequest {
  name?: string;
  amount?: number;
  stage?: OpportunityStage;
  status?: OpportunityStatus;
  probability?: number;
  expected_close_date?: string;
  source?: string;
  description?: string;
}

export interface StageStatistics {
  stage: OpportunityStage;
  count: number;
  total_amount: number;
  win_rate: number;
}
