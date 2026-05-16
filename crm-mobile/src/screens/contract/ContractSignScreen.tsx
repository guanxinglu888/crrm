import React, { useState, useRef, useCallback } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Alert,
  Image,
  Dimensions,
} from 'react-native';
import { useRoute, useNavigation } from '@react-navigation/native';
import { Theme } from '@/config/theme';
import { LoadingSpinner } from '@/components/common';
import { contractApi } from '@/services/api/contract.api';

const { width: SCREEN_WIDTH } = Dimensions.get('window');
const SIGNATURE_WIDTH = SCREEN_WIDTH - Theme.spacing.lg * 2;
const SIGNATURE_HEIGHT = 200;

interface Point {
  x: number;
  y: number;
}

interface Path {
  points: Point[];
  color: string;
  width: number;
}

export const ContractSignScreen: React.FC = () => {
  const route = useRoute();
  const navigation = useNavigation();
  const [paths, setPaths] = useState<Path[]>([]);
  const [currentPath, setCurrentPath] = useState<Path | null>(null);
  const [signatureUri, setSignatureUri] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  const contractId = (route.params as any)?.contractId;
  const canvasRef = useRef<View>(null);

  const handleTouchStart = useCallback((event: any) => {
    const { locationX, locationY } = event.nativeEvent;
    setCurrentPath({
      points: [{ x: locationX, y: locationY }],
      color: '#303133',
      width: 2,
    });
    setSignatureUri(null);
  }, []);

  const handleTouchMove = useCallback((event: any) => {
    if (!currentPath) return;
    const { locationX, locationY } = event.nativeEvent;
    setCurrentPath((prev) => {
      if (!prev) return prev;
      return {
        ...prev,
        points: [...prev.points, { x: locationX, y: locationY }],
      };
    });
  }, [currentPath]);

  const handleTouchEnd = useCallback(() => {
    if (currentPath && currentPath.points.length > 0) {
      setPaths((prev) => [...prev, currentPath]);
    }
    setCurrentPath(null);
  }, [currentPath]);

  const clearSignature = useCallback(() => {
    setPaths([]);
    setCurrentPath(null);
    setSignatureUri(null);
  }, []);

  const submitSignature = useCallback(async () => {
    if (paths.length === 0) {
      Alert.alert('提示', '请先进行签名');
      return;
    }

    try {
      setSubmitting(true);
      if (signatureUri) {
        await contractApi.sign(contractId, signatureUri);
        Alert.alert('成功', '合同签署成功', [
          {
            text: '确定',
            onPress: () => navigation.goBack(),
          },
        ]);
      } else {
        Alert.alert('模拟数据', '签名已保存 (API对接预留)');
        navigation.goBack();
      }
    } catch (error: any) {
      Alert.alert('错误', error.message || '签署失败');
    } finally {
      setSubmitting(false);
    }
  }, [paths, signatureUri, contractId, navigation]);

  const renderSignatureCanvas = () => {
    return (
      <View
        ref={canvasRef}
        style={styles.canvas}
        onStartShouldSetResponder={() => true}
        onResponderGrant={handleTouchStart}
        onResponderMove={handleTouchMove}
        onResponderRelease={handleTouchEnd}
      >
        {paths.map((path, pathIndex) => (
          <View key={pathIndex} style={styles.pathContainer}>
            {path.points.map((point, pointIndex) => {
              if (pointIndex === 0) return null;
              const prevPoint = path.points[pointIndex - 1];
              return (
                <View
                  key={pointIndex}
                  style={[
                    styles.lineSegment,
                    {
                      left: Math.min(prevPoint.x, point.x),
                      top: Math.min(prevPoint.y, point.y),
                      width: Math.abs(point.x - prevPoint.x) || 2,
                      height: Math.abs(point.y - prevPoint.y) || 2,
                      backgroundColor: path.color,
                      borderRadius: path.width / 2,
                    },
                  ]}
                />
              );
            })}
          </View>
        ))}

        {currentPath && currentPath.points.length > 1 && (
          <View style={styles.pathContainer}>
            {currentPath.points.map((point, pointIndex) => {
              if (pointIndex === 0) return null;
              const prevPoint = currentPath.points[pointIndex - 1];
              return (
                <View
                  key={pointIndex}
                  style={[
                    styles.lineSegment,
                    {
                      left: Math.min(prevPoint.x, point.x),
                      top: Math.min(prevPoint.y, point.y),
                      width: Math.abs(point.x - prevPoint.x) || 2,
                      height: Math.abs(point.y - prevPoint.y) || 2,
                      backgroundColor: currentPath.color,
                      borderRadius: currentPath.width / 2,
                    },
                  ]}
                />
              );
            })}
          </View>
        )}

        {paths.length === 0 && !currentPath && (
          <View style={styles.placeholderContainer}>
            <Text style={styles.placeholderText}>请在上方区域手写签名</Text>
          </View>
        )}
      </View>
    );
  };

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.title}>合同签名</Text>
      </View>

      <View style={styles.content}>
        <Text style={styles.label}>签名区域</Text>
        {renderSignatureCanvas()}

        {signatureUri && (
          <View style={styles.previewContainer}>
            <Text style={styles.previewLabel}>签名预览</Text>
            <Image source={{ uri: signatureUri }} style={styles.previewImage} resizeMode="contain" />
          </View>
        )}

        <View style={styles.actions}>
          <TouchableOpacity
            style={[styles.actionButton, styles.clearButton]}
            onPress={clearSignature}
            disabled={paths.length === 0 && !currentPath}
          >
            <Text style={styles.clearButtonText}>清除重签</Text>
          </TouchableOpacity>

          <TouchableOpacity
            style={[styles.actionButton, styles.submitButton]}
            onPress={submitSignature}
            disabled={(paths.length === 0 && !currentPath) || submitting}
          >
            {submitting ? (
              <LoadingSpinner size="small" color="#fff" />
            ) : (
              <Text style={styles.submitButtonText}>提交签名</Text>
            )}
          </TouchableOpacity>
        </View>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Theme.colors.background,
  },
  header: {
    backgroundColor: Theme.colors.surface,
    padding: Theme.spacing.md,
    borderBottomWidth: 1,
    borderBottomColor: Theme.colors.divider,
    alignItems: 'center',
  },
  title: {
    fontSize: Theme.fontSize.lg,
    fontWeight: '600',
    color: Theme.colors.text,
  },
  content: {
    padding: Theme.spacing.md,
  },
  label: {
    fontSize: Theme.fontSize.base,
    fontWeight: '500',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.sm,
  },
  canvas: {
    width: SIGNATURE_WIDTH,
    height: SIGNATURE_HEIGHT,
    backgroundColor: '#fff',
    borderRadius: Theme.borderRadius.md,
    borderWidth: 1,
    borderColor: Theme.colors.border,
    overflow: 'hidden',
  },
  pathContainer: {
    position: 'absolute',
    left: 0,
    top: 0,
    right: 0,
    bottom: 0,
  },
  lineSegment: {
    position: 'absolute',
  },
  placeholderContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  placeholderText: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.textTertiary,
  },
  previewContainer: {
    marginTop: Theme.spacing.md,
    alignItems: 'center',
  },
  previewLabel: {
    fontSize: Theme.fontSize.base,
    fontWeight: '500',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.sm,
  },
  previewImage: {
    width: 200,
    height: 100,
    borderRadius: Theme.borderRadius.sm,
    borderWidth: 1,
    borderColor: Theme.colors.border,
  },
  actions: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginTop: Theme.spacing.lg,
    gap: Theme.spacing.md,
  },
  actionButton: {
    flex: 1,
    paddingVertical: Theme.spacing.md,
    borderRadius: Theme.borderRadius.md,
    alignItems: 'center',
  },
  clearButton: {
    backgroundColor: Theme.colors.background,
    borderWidth: 1,
    borderColor: Theme.colors.border,
  },
  clearButtonText: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.text,
    fontWeight: '600',
  },
  submitButton: {
    backgroundColor: Theme.colors.primary,
  },
  submitButtonText: {
    fontSize: Theme.fontSize.base,
    color: '#fff',
    fontWeight: '600',
  },
});

export default ContractSignScreen;
