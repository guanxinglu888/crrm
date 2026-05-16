import React from 'react';
import { TouchableOpacity, Text, StyleSheet, ActivityIndicator } from 'react-native';
import { Theme } from '@/config/theme';

interface ButtonProps {
  title: string;
  onPress: () => void;
  variant?: 'primary' | 'secondary' | 'outline' | 'text';
  size?: 'small' | 'medium' | 'large';
  disabled?: boolean;
  loading?: boolean;
  fullWidth?: boolean;
}

export const Button: React.FC<ButtonProps> = ({
  title,
  onPress,
  variant = 'primary',
  size = 'medium',
  disabled = false,
  loading = false,
  fullWidth = false,
}) => {
  const getButtonStyle = (): object => {
    const baseStyle = [styles.button];
    
    if (fullWidth) baseStyle.push(styles.fullWidth);
    
    switch (variant) {
      case 'primary':
        baseStyle.push(styles.primary);
        break;
      case 'secondary':
        baseStyle.push(styles.secondary);
        break;
      case 'outline':
        baseStyle.push(styles.outline);
        break;
      case 'text':
        baseStyle.push(styles.textButton);
        break;
    }
    
    switch (size) {
      case 'small':
        baseStyle.push(styles.small);
        break;
      case 'large':
        baseStyle.push(styles.large);
        break;
      default:
        baseStyle.push(styles.medium);
    }
    
    if (disabled || loading) baseStyle.push(styles.disabled);
    
    return baseStyle;
  };

  const getTextStyle = (): object => {
    const textStyle = [styles.text];
    
    switch (variant) {
      case 'primary':
      case 'secondary':
        textStyle.push(styles.textWhite);
        break;
      case 'outline':
      case 'text':
        textStyle.push(variant === 'outline' ? styles.textPrimary : styles.textSecondary);
        break;
    }
    
    switch (size) {
      case 'small':
        textStyle.push(styles.textSmall);
        break;
      case 'large':
        textStyle.push(styles.textLarge);
        break;
    }
    
    return textStyle;
  };

  return (
    <TouchableOpacity
      style={getButtonStyle()}
      onPress={onPress}
      disabled={disabled || loading}
      activeOpacity={0.7}
    >
      {loading ? (
        <ActivityIndicator color={variant === 'outline' || variant === 'text' ? Theme.colors.primary : '#fff'} />
      ) : (
        <Text style={getTextStyle()}>{title}</Text>
      )}
    </TouchableOpacity>
  );
};

const styles = StyleSheet.create({
  button: {
    borderRadius: Theme.borderRadius.md,
    alignItems: 'center',
    justifyContent: 'center',
    flexDirection: 'row',
  },
  fullWidth: { width: '100%' },
  primary: { backgroundColor: Theme.colors.primary },
  secondary: { backgroundColor: Theme.colors.secondary },
  outline: {
    borderWidth: 1,
    borderColor: Theme.colors.primary,
    backgroundColor: 'transparent',
  },
  textButton: { backgroundColor: 'transparent' },
  small: { paddingVertical: Theme.spacing.sm, paddingHorizontal: Theme.spacing.md },
  medium: { paddingVertical: Theme.spacing.md, paddingHorizontal: Theme.spacing.lg },
  large: { paddingVertical: Theme.spacing.lg, paddingHorizontal: Theme.spacing.xl },
  disabled: { opacity: 0.5 },
  text: { fontWeight: '600' },
  textWhite: { color: '#fff' },
  textPrimary: { color: Theme.colors.primary },
  textSecondary: { color: Theme.colors.textSecondary },
  textSmall: { fontSize: Theme.fontSize.sm },
  textLarge: { fontSize: Theme.fontSize.lg },
});

export default Button;
