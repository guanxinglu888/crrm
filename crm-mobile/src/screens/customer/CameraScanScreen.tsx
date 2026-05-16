import React, { useState, useEffect } from 'react';
import {
  View,
  Text,
  StyleSheet,
  TouchableOpacity,
  Alert,
  ActivityIndicator,
  ScrollView,
} from 'react-native';
import { Camera } from 'expo-camera';
import * as ImagePicker from 'expo-image-picker';
import { useNavigation } from '@react-navigation/native';
import { Theme } from '@/config/theme';
import { Input, Button, LoadingSpinner, EmptyState } from '@/components/common';
import { customerApi } from '@/services/api/customer.api';

interface OCRResult {
  name: string;
  company: string;
  title: string;
  phone: string;
  email: string;
  address: string;
}

export const CameraScanScreen: React.FC = () => {
  const navigation = useNavigation();
  const [hasPermission, setHasPermission] = useState<boolean | null>(null);
  const [cameraType, setCameraType] = useState(Camera.Constants.Type.back);
  const [scanning, setScanning] = useState(false);
  const [ocrResult, setOcrResult] = useState<OCRResult | null>(null);
  const [imageUri, setImageUri] = useState<string | null>(null);

  useEffect(() => {
    (async () => {
      const { status } = await Camera.requestCameraPermissionsAsync();
      setHasPermission(status === 'granted');
    })();
  }, []);

  const takePicture = async () => {
    if (!hasPermission) {
      Alert.alert('权限不足', '需要相机权限才能拍照');
      return;
    }

    try {
      const { status } = await ImagePicker.requestCameraPermissionsAsync();
      if (status !== 'granted') {
        Alert.alert('权限不足', '需要相机权限');
        return;
      }

      const result = await ImagePicker.launchCameraAsync({
        mediaTypes: ImagePicker.MediaTypeOptions.Images,
        allowsEditing: true,
        aspect: [4, 3],
        quality: 0.8,
      });

      if (!result.canceled && result.assets[0]) {
        setImageUri(result.assets[0].uri);
        performOCR(result.assets[0].uri);
      }
    } catch (error: any) {
      Alert.alert('拍照失败', error.message);
    }
  };

  const pickFromAlbum = async () => {
    try {
      const { status } = await ImagePicker.requestMediaLibraryPermissionsAsync();
      if (status !== 'granted') {
        Alert.alert('权限不足', '需要相册访问权限');
        return;
      }

      const result = await ImagePicker.launchImageLibraryAsync({
        mediaTypes: ImagePicker.MediaTypeOptions.Images,
        allowsEditing: true,
        aspect: [4, 3],
        quality: 0.8,
      });

      if (!result.canceled && result.assets[0]) {
        setImageUri(result.assets[0].uri);
        performOCR(result.assets[0].uri);
      }
    } catch (error: any) {
      Alert.alert('选择图片失败', error.message);
    }
  };

  const performOCR = async (uri: string) => {
    setScanning(true);
    try {
      const response = await customerApi.scanCard(uri);
      const data = response.data;

      setOcrResult({
        name: data.name || '',
        company: data.company || '',
        title: data.title || '',
        phone: data.phone || '',
        email: data.email || '',
        address: data.address || '',
      });
    } catch (error: any) {
      const message = error?.response?.data?.message || error?.message;
      Alert.alert('识别失败', message || 'OCR识别失败，请重新拍摄');
    } finally {
      setScanning(false);
    }
  };

  const handleCreateCustomer = () => {
    if (!ocrResult) return;

    navigation.navigate('CustomerForm' as never, {
      ocrData: {
        name: ocrResult.name,
        company: ocrResult.company,
        phone: ocrResult.phone,
        email: ocrResult.email,
        address: ocrResult.address,
      },
    } as never);
  };

  const handleRescan = () => {
    setImageUri(null);
    setOcrResult(null);
  };

  if (hasPermission === null) {
    return <LoadingSpinner fullscreen text="请求相机权限..." />;
  }

  if (hasPermission === false) {
    return (
      <EmptyState
        icon="📷"
        title="无相机权限"
        description="请在设置中允许访问相机"
        actionLabel="去设置"
        onAction={() => {}}
      />
    );
  }

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <TouchableOpacity onPress={() => navigation.goBack()} style={styles.backButton}>
          <Text style={styles.backButtonText}>← 返回</Text>
        </TouchableOpacity>
        <Text style={styles.title}>扫描名片</Text>
      </View>

      {!imageUri ? (
        <View style={styles.cameraSection}>
          <View style={styles.cameraPlaceholder}>
            <Text style={styles.cameraIcon}>📷</Text>
            <Text style={styles.cameraText}>将名片放入框内</Text>
            <Text style={styles.cameraHint}>自动识别名片信息</Text>
          </View>

          <View style={styles.cameraControls}>
            <TouchableOpacity
              style={styles.cameraButton}
              onPress={takePicture}
            >
              <Text style={styles.cameraButtonIcon}>📸</Text>
              <Text style={styles.cameraButtonText}>拍照</Text>
            </TouchableOpacity>

            <TouchableOpacity
              style={[styles.cameraButton, styles.albumButton]}
              onPress={pickFromAlbum}
            >
              <Text style={styles.cameraButtonIcon}>🖼️</Text>
              <Text style={styles.cameraButtonText}>从相册选择</Text>
            </TouchableOpacity>
          </View>
        </View>
      ) : scanning ? (
        <LoadingSpinner fullscreen text="正在识别名片..." />
      ) : ocrResult ? (
        <View style={styles.resultSection}>
          <Text style={styles.resultTitle}>✅ 识别结果</Text>
          <Text style={styles.resultHint}>您可以手动修改以下信息</Text>

          <View style={styles.formContainer}>
            <Input label="姓名" value={ocrResult.name} onChangeText={() => {}} />
            <Input label="公司" value={ocrResult.company} onChangeText={() => {}} />
            <Input label="职位" value={ocrResult.title} onChangeText={() => {}} />
            <Input
              label="手机"
              value={ocrResult.phone}
              onChangeText={() => {}}
              keyboardType="phone-pad"
            />
            <Input
              label="邮箱"
              value={ocrResult.email}
              onChangeText={() => {}}
              keyboardType="email-address"
            />
            <Input label="地址" value={ocrResult.address} onChangeText={() => {}} multiline />
          </View>

          <View style={styles.actionButtons}>
            <Button
              title="重新扫描"
              onPress={handleRescan}
              variant="outline"
              size="large"
              fullWidth
            />
            <Button
              title="确认创建客户"
              onPress={handleCreateCustomer}
              variant="primary"
              size="large"
              fullWidth
            />
          </View>
        </View>
      ) : (
        <EmptyState
          icon="❌"
          title="识别失败"
          description="无法识别名片，请重新拍摄"
          actionLabel="重新拍摄"
          onAction={handleRescan}
        />
      )}
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Theme.colors.background,
  },
  header: {
    padding: Theme.spacing.lg,
    backgroundColor: Theme.colors.surface,
  },
  backButton: {
    marginBottom: Theme.spacing.md,
  },
  backButtonText: {
    fontSize: Theme.fontSize.base,
    color: Theme.colors.primary,
    fontWeight: '600',
  },
  title: {
    fontSize: Theme.fontSize.xxl,
    fontWeight: 'bold',
    color: Theme.colors.text,
  },
  cameraSection: {
    padding: Theme.spacing.lg,
  },
  cameraPlaceholder: {
    backgroundColor: Theme.colors.surface,
    borderRadius: Theme.borderRadius.lg,
    padding: Theme.spacing.xxl,
    alignItems: 'center',
    marginBottom: Theme.spacing.lg,
    borderWidth: 2,
    borderColor: Theme.colors.primary,
    borderStyle: 'dashed',
  },
  cameraIcon: {
    fontSize: 64,
    marginBottom: Theme.spacing.md,
  },
  cameraText: {
    fontSize: Theme.fontSize.lg,
    fontWeight: '600',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.xs,
  },
  cameraHint: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textTertiary,
  },
  cameraControls: {
    flexDirection: 'row',
    gap: Theme.spacing.md,
  },
  cameraButton: {
    flex: 1,
    backgroundColor: Theme.colors.surface,
    borderRadius: Theme.borderRadius.lg,
    padding: Theme.spacing.lg,
    alignItems: 'center',
    ...Theme.shadows.md,
  },
  albumButton: {
    backgroundColor: Theme.colors.background,
  },
  cameraButtonIcon: {
    fontSize: Theme.fontSize.xxxl,
    marginBottom: Theme.spacing.sm,
  },
  cameraButtonText: {
    fontSize: Theme.fontSize.base,
    fontWeight: '600',
    color: Theme.colors.text,
  },
  resultSection: {
    padding: Theme.spacing.lg,
  },
  resultTitle: {
    fontSize: Theme.fontSize.xl,
    fontWeight: 'bold',
    color: Theme.colors.text,
    marginBottom: Theme.spacing.xs,
  },
  resultHint: {
    fontSize: Theme.fontSize.sm,
    color: Theme.colors.textTertiary,
    marginBottom: Theme.spacing.lg,
  },
  formContainer: {
    backgroundColor: Theme.colors.surface,
    borderRadius: Theme.borderRadius.lg,
    padding: Theme.spacing.lg,
    ...Theme.shadows.md,
    marginBottom: Theme.spacing.lg,
  },
  actionButtons: {
    gap: Theme.spacing.md,
  },
});

export default CameraScanScreen;
