export type RootStackParamList = {
  AuthStack: undefined;
  MainTabs: undefined;
};

export type AuthStackParamList = {
  Login: undefined;
  Register: undefined;
  ForgotPassword: undefined;
};

export type MainTabParamList = {
  Home: undefined;
  CustomerList: undefined;
  OpportunityList: undefined;
  Notification: undefined;
  Profile: undefined;
};

export type CustomerStackParamList = {
  CustomerList: undefined;
  CustomerDetail: { customerId: number };
  CustomerForm: { customerId?: number; ocrData?: any };
  CameraScan: undefined;
};

export type OpportunityStackParamList = {
  OpportunityList: undefined;
  OpportunityDetail: { opportunityId: number };
  OpportunityFunnel: undefined;
  OpportunityForm: undefined;
};

export type FollowUpStackParamList = {
  FollowUpList: undefined;
  FollowUpForm: { customerId: number };
};

export type ContractStackParamList = {
  ContractList: undefined;
  ContractDetail: { id: number };
  ContractSign: { id: number };
};

export type RenewalStackParamList = {
  RenewalList: undefined;
  RenewalDetail: { id: number };
  RenewalForm: { mode: 'create' | 'edit'; id?: number };
};

declare global {
  namespace ReactNavigation {
    interface RootParamList extends RootStackParamList {}
  }
}

export default RootStackParamList;
