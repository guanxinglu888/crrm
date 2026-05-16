import React, {createContext, useContext, useState, useCallback} from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Animated,
  Dimensions,
} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import {Colors, FontSize, Spacing, BorderRadius} from '../theme';

const {width: SCREEN_WIDTH} = Dimensions.get('window');

const ToastContext = createContext();

export const useToast = () => {
  const context = useContext(ToastContext);
  if (!context) {
    throw new Error('useToast must be used within a ToastProvider');
  }
  return context;
};

let toastId = 0;

const ToastProvider = ({children}) => {
  const [toasts, setToasts] = useState([]);

  const addToast = useCallback((message, type = 'info', duration = 3000) => {
    const id = ++toastId;
    const newToast = {
      id,
      message,
      type,
      animatedValue: new Animated.Value(0),
    };

    setToasts((prev) => [...prev, newToast]);

    Animated.spring(newToast.animatedValue, {
      toValue: 1,
      useNativeDriver: true,
      tension: 100,
      friction: 8,
    }).start();

    setTimeout(() => {
      Animated.timing(newToast.animatedValue, {
        toValue: 0,
        duration: 300,
        useNativeDriver: true,
      }).start(() => {
        setToasts((prev) => prev.filter((t) => t.id !== id));
      });
    }, duration);

    return id;
  }, []);

  const removeToast = useCallback((id) => {
    const toast = toasts.find((t) => t.id === id);
    if (toast) {
      Animated.timing(toast.animatedValue, {
        toValue: 0,
        duration: 200,
        useNativeDriver: true,
      }).start(() => {
        setToasts((prev) => prev.filter((t) => t.id !== id));
      });
    }
  }, [toasts]);

  return (
    <ToastContext.Provider value={{addToast, removeToast}}>
      {children}
      <View style={styles.toastContainer} pointerEvents="none">
        {toasts.map((toast) => (
          <Animated.View
            key={toast.id}
            style={[
              styles.toast,
              styles[`toast${toast.type.charAt(0).toUpperCase() + toast.type.slice(1)}`],
              {
                transform: [
                  {
                    translateY: toast.animatedValue.interpolate({
                      inputRange: [0, 1],
                      outputRange: [-100, 0],
                    }),
                  },
                ],
                opacity: toast.animatedValue,
              },
            ]}>
            <Icon
              name={
                toast.type === 'success'
                  ? 'check-circle'
                  : toast.type === 'error'
                  ? 'error'
                  : toast.type === 'warning'
                  ? 'warning'
                  : 'info'
              }
              size={20}
              color="#fff"
              style={styles.toastIcon}
            />
            <Text style={styles.toastText}>{toast.message}</Text>
          </Animated.View>
        ))}
      </View>
    </ToastContext.Provider>
  );
};

const ModalContext = createContext();

export const useModal = () => {
  const context = useContext(ModalContext);
  if (!context) {
    throw new Error('useModal must be used within a ModalProvider');
  }
  return context;
};

const ModalProvider = ({children}) => {
  const [modal, setModal] = useState(null);

  const showModal = useCallback(
    (config) =>
      new Promise((resolve) => {
        setModal({
          ...config,
          onConfirm: () => {
            resolve(true);
            setModal(null);
          },
          onCancel: () => {
            resolve(false);
            setModal(null);
          },
        });
      }),
    []
  );

  const hideModal = useCallback(() => {
    setModal(null);
  }, []);

  return (
    <ModalContext.Provider value={{showModal, hideModal}}>
      {children}
      {modal && (
        <View style={styles.modalOverlay}>
          <View style={styles.modalContent}>
            {modal.icon && (
              <Icon name={modal.icon} size={48} color={modal.iconColor || Colors.primary} />
            )}
            <Text style={styles.modalTitle}>{modal.title || '提示'}</Text>
            <Text style={styles.modalMessage}>{modal.message}</Text>

            <View style={styles.modalActions}>
              {modal.showCancel !== false && (
                <TouchableOpacity
                  style={[styles.modalBtn, styles.modalBtnCancel]}
                  onPress={modal.onCancel}>
                  <Text style={styles.modalBtnTextCancel}>
                    {modal.cancelText || '取消'}
                  </Text>
                </TouchableOpacity>
              )}
              <TouchableOpacity
                style={[
                  styles.modalBtn,
                  styles.modalBtnConfirm,
                  modal.danger && styles.modalBtnDanger,
                ]}
                onPress={modal.onConfirm}>
                <Text
                  style={[
                    styles.modalBtnTextConfirm,
                    modal.danger && styles.modalBtnTextDanger,
                  ]}>
                  {modal.confirmText || '确定'}
                </Text>
              </TouchableOpacity>
            </View>
          </View>
        </View>
      )}
    </ModalContext.Provider>
  );
};

const LoadingContext = createContext();

export const useLoading = () => {
  const context = useContext(LoadingContext);
  if (!context) {
    throw new Error('useLoading must be used within a LoadingProvider');
  }
  return context;
};

const LoadingProvider = ({children}) => {
  const [loading, setLoading] = useState(false);
  const [loadingText, setLoadingText] = useState('');

  const showLoading = useCallback((text = '加载中...') => {
    setLoadingText(text);
    setLoading(true);
  }, []);

  const hideLoading = useCallback(() => {
    setLoading(false);
  }, []);

  return (
    <LoadingContext.Provider value={{showLoading, hideLoading, loading}}>
      {children}
      {loading && (
        <View style={styles.loadingOverlay}>
          <View style={styles.loadingContent}>
            <Text style={styles.loadingText}>{loadingText}</Text>
          </View>
        </View>
      )}
    </LoadingContext.Provider>
  );
};

const styles = StyleSheet.create({
  toastContainer: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    alignItems: 'center',
    paddingTop: Guidelines.statusBarHeight + Spacing.lg,
    zIndex: 9999,
  },
  toast: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#333',
    paddingHorizontal: Spacing.lg,
    paddingVertical: Spacing.md + Spacing.sm,
    borderRadius: BorderRadius.lg,
    marginHorizontal: Spacing.lg,
    maxWidth: SCREEN_WIDTH - Spacing.xxl * 2,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 4},
    shadowOpacity: 0.2,
    shadowRadius: 8,
    elevation: 10,
  },
  toastSuccess: {
    backgroundColor: '#67c23a',
  },
  toastError: {
    backgroundColor: '#f56c6c',
  },
  toastWarning: {
    backgroundColor: '#e6a23c',
  },
  toastInfo: {
    backgroundColor: '#909399',
  },
  toastIcon: {
    marginRight: Spacing.sm,
  },
  toastText: {
    flex: 1,
    fontSize: FontSize.md,
    color: '#fff',
    fontWeight: '500',
  },
  modalOverlay: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: 'rgba(0,0,0,0.5)',
    justifyContent: 'center',
    alignItems: 'center',
    zIndex: 9998,
  },
  modalContent: {
    backgroundColor: '#fff',
    borderRadius: BorderRadius.xl * 1.5,
    padding: Spacing.xxxl,
    marginHorizontal: Spacing.xxxl,
    width: SCREEN_WIDTH - Spacing.xxxl * 2,
    alignItems: 'center',
    elevation: 10,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 8},
    shadowOpacity: 0.25,
    shadowRadius: 16,
  },
  modalTitle: {
    fontSize: FontSize.xl,
    fontWeight: 'bold',
    color: Colors.textPrimary,
    marginTop: Spacing.lg,
    marginBottom: Spacing.md,
    textAlign: 'center',
  },
  modalMessage: {
    fontSize: FontSize.md,
    color: Colors.textSecondary,
    textAlign: 'center',
    lineHeight: 22,
    marginBottom: Spacing.xl,
  },
  modalActions: {
    flexDirection: 'row',
    width: '100%',
  },
  modalBtn: {
    flex: 1,
    paddingVertical: Spacing.md + Spacing.sm,
    borderRadius: BorderRadius.lg,
    alignItems: 'center',
  },
  modalBtnCancel: {
    backgroundColor: Colors.bgSecondary,
    marginRight: Spacing.md,
  },
  modalBtnConfirm: {
    backgroundColor: Colors.primary,
  },
  modalBtnDanger: {
    backgroundColor: Colors.danger,
  },
  modalBtnTextCancel: {
    fontSize: FontSize.md,
    fontWeight: '600',
    color: Colors.textRegular,
  },
  modalBtnTextConfirm: {
    fontSize: FontSize.md,
    fontWeight: '600',
    color: '#fff',
  },
  modalBtnTextDanger: {
    color: '#fff',
  },
  loadingOverlay: {
    ...StyleSheet.absoluteFillObject,
    backgroundColor: 'rgba(255,255,255,0.9)',
    justifyContent: 'center',
    alignItems: 'center',
    zIndex: 9997,
  },
  loadingContent: {
    alignItems: 'center',
  },
  loadingText: {
    marginTop: Spacing.lg,
    fontSize: FontSize.md,
    color: Colors.textSecondary,
  },
});

export {ToastProvider, ModalProvider, LoadingProvider};
