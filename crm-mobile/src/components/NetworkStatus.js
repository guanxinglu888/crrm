import React from 'react';
import {View, Text, StyleSheet, TouchableOpacity} from 'react-native';
import Icon from 'react-native-vector-icons/MaterialIcons';
import {Colors, Spacing} from '../theme';
import offlineService from '../services/OfflineService';

const NetworkStatus = () => {
  const [isOnline, setIsOnline] = React.useState(offlineService.isOnline);
  const [pendingCount, setPendingCount] = React.useState(0);

  React.useEffect(() => {
    const unsubscribe = offlineService.addListener((online) => {
      setIsOnline(online);
    });

    checkPendingCount();

    return () => {
      unsubscribe();
    };
  }, []);

  const checkPendingCount = async () => {
    const count = await offlineService.getPendingCount();
    setPendingCount(count);
  };

  const handleSync = async () => {
    const result = await offlineService.syncPendingOperations();
    if (result?.success) {
      setPendingCount(0);
    }
  };

  if (isOnline && pendingCount === 0) {
    return null;
  }

  return (
    <View style={[styles.container, isOnline ? styles.online : styles.offline]}>
      <Icon
        name={isOnline ? 'cloud-done' : 'cloud-off'}
        size={16}
        color="#fff"
        style={styles.icon}
      />
      <Text style={styles.text}>
        {!isOnline
          ? '当前处于离线模式'
          : `有 ${pendingCount} 个操作待同步`}
      </Text>

      {isOnline && pendingCount > 0 && (
        <TouchableOpacity onPress={handleSync} style={styles.syncBtn}>
          <Text style={styles.syncText}>立即同步</Text>
        </TouchableOpacity>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: Spacing.sm,
    paddingHorizontal: Spacing.md,
  },
  online: {
    backgroundColor: Colors.warning,
  },
  offline: {
    backgroundColor: Colors.danger,
  },
  icon: {
    marginRight: Spacing.xs,
  },
  text: {
    color: '#fff',
    fontSize: 12,
    flex: 1,
  },
  syncBtn: {
    marginLeft: Spacing.sm,
  },
  syncText: {
    color: '#fff',
    fontSize: 12,
    fontWeight: '600',
  },
});

export default NetworkStatus;
