import React, {createContext, useContext, useReducer, useEffect} from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';

const AppContext = createContext();

const initialState = {
  user: null,
  token: null,
  isAuthenticated: false,
  loading: true,
  theme: 'light',
  language: 'zh',
};

const appReducer = (state, action) => {
  switch (action.type) {
    case 'LOGIN':
      return {
        ...state,
        user: action.payload.user,
        token: action.payload.token,
        isAuthenticated: true,
        loading: false,
      };
    case 'LOGOUT':
      return {
        ...initialState,
        loading: false,
      };
    case 'SET_LOADING':
      return {
        ...state,
        loading: action.payload,
      };
    case 'UPDATE_USER':
      return {
        ...state,
        user: {...state.user, ...action.payload},
      };
    case 'SET_THEME':
      return {
        ...state,
        theme: action.payload,
      };
    default:
      return state;
  }
};

export const AppProvider = ({children}) => {
  const [state, dispatch] = useReducer(appReducer, initialState);

  useEffect(() => {
    checkAuthStatus();
  }, []);

  const checkAuthStatus = async () => {
    try {
      const token = await AsyncStorage.getItem('token');
      const userInfo = await AsyncStorage.getItem('userInfo');

      if (token && userInfo) {
        dispatch({
          type: 'LOGIN',
          payload: {
            token,
            user: JSON.parse(userInfo),
          },
        });
      } else {
        dispatch({type: 'SET_LOADING', payload: false});
      }
    } catch (error) {
      console.error('检查认证状态失败:', error);
      dispatch({type: 'SET_LOADING', payload: false});
    }
  };

  const login = async (token, user) => {
    try {
      await AsyncStorage.setItem('token', token);
      await AsyncStorage.setItem('userInfo', JSON.stringify(user));
      dispatch({
        type: 'LOGIN',
        payload: {token, user},
      });
    } catch (error) {
      console.error('登录失败:', error);
      throw error;
    }
  };

  const logout = async () => {
    try {
      await AsyncStorage.removeItem('token');
      await AsyncStorage.removeItem('userInfo');
      dispatch({type: 'LOGOUT'});
    } catch (error) {
      console.error('登出失败:', error);
      throw error;
    }
  };

  const updateUser = async (userData) => {
    try {
      const updatedUser = {...state.user, ...userData};
      await AsyncStorage.setItem('userInfo', JSON.stringify(updatedUser));
      dispatch({type: 'UPDATE_USER', payload: userData});
    } catch (error) {
      console.error('更新用户信息失败:', error);
      throw error;
    }
  };

  return (
    <AppContext.Provider
      value={{
        ...state,
        login,
        logout,
        updateUser,
        dispatch,
      }}>
      {children}
    </AppContext.Provider>
  );
};

export const useAppContext = () => {
  const context = useContext(AppContext);
  if (!context) {
    throw new Error('useAppContext 必须在 AppProvider 内使用');
  }
  return context;
};

export default AppContext;
