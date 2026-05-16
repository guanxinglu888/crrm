const ENV = {
  development: {
    API_BASE_URL: 'http://localhost:8089/api',
    TIMEOUT: 15000,
    ENABLE_DEBUG: true,
  },
  production: {
    API_BASE_URL: 'https://your-domain.com/api',
    TIMEOUT: 10000,
    ENABLE_DEBUG: false,
  },
};

const getCurrentEnv = () => {
  return __DEV__ ? ENV.development : ENV.production;
};

export const AppConfig = {
  ...getCurrentEnv(),
  APP_NAME: 'CRM移动端',
  APP_VERSION: '1.0.0',
  DEFAULT_PAGE_SIZE: 20,
  MAX_PAGE_SIZE: 50,
  TOKEN_REFRESH_THRESHOLD: 300000, // 5分钟前刷新
};

export default AppConfig;
