export const NavigationConfig = {
  AUTH_STACK: 'AuthStack',
  MAIN_TABS: 'MainTabs',

  ROUTES: {
    // Auth routes
    LOGIN: 'Login',
    REGISTER: 'Register',
    FORGOT_PASSWORD: 'ForgotPassword',

    // Main tab routes
    HOME: 'Home',
    CUSTOMER_LIST: 'CustomerList',
    OPPORTUNITY_LIST: 'OpportunityList',
    NOTIFICATION: 'Notification',
    PROFILE: 'Profile',

    // Customer routes
    CUSTOMER_DETAIL: 'CustomerDetail',
    CUSTOMER_FORM: 'CustomerForm',
    CUSTOMER_SEARCH: 'CustomerSearch',

    // Opportunity routes
    OPPORTUNITY_DETAIL: 'OpportunityDetail',
    OPPORTUNITY_FUNNEL: 'OpportunityFunnel',
    OPPORTUNITY_FORM: 'OpportunityForm',

    // FollowUp routes
    FOLLOWUP_LIST: 'FollowUpList',
    FOLLOWUP_FORM: 'FollowUpForm',

    // Contract routes
    CONTRACT_LIST: 'ContractList',
    CONTRACT_DETAIL: 'ContractDetail',
    CONTRACT_SIGN: 'ContractSign',

    // Renewal routes
    RENEWAL_LIST: 'RenewalList',
    RENEWAL_DETAIL: 'RenewalDetail',
    RENEWAL_FORM: 'RenewalForm',

    // Delivery routes
    DELIVERY_LIST: 'DeliveryList',
    DELIVERY_DETAIL: 'DeliveryDetail',
  },

  TAB_CONFIG: [
    {
      name: 'Home',
      label: '首页',
      icon: 'home-outline',
      focusedIcon: 'home',
    },
    {
      name: 'CustomerList',
      label: '客户',
      icon: 'people-outline',
      focusedIcon: 'people',
    },
    {
      name: 'OpportunityList',
      label: '商机',
      icon: 'briefcase-outline',
      focusedIcon: 'briefcase',
    },
    {
      name: 'Notification',
      label: '消息',
      icon: 'bell-outline',
      focusedIcon: 'bell',
    },
    {
      name: 'Profile',
      label: '我的',
      icon: 'person-outline',
      focusedIcon: 'person',
    },
  ],
} as const;

export type RouteName = typeof NavigationConfig.ROUTES[keyof typeof NavigationConfig.ROUTES];
export default NavigationConfig;
