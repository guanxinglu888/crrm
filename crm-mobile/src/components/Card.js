import React from 'react';
import {View, StyleSheet, TouchableOpacity} from 'react-native';
import {Colors, BorderRadius, Spacing} from '../theme';

const Card = ({children, style, onPress, padding = true}) => {
  const cardStyle = [
    styles.card,
    padding && styles.padding,
    onPress && styles.pressable,
    style,
  ];

  if (onPress) {
    return (
      <TouchableOpacity style={cardStyle} onPress={onPress} activeOpacity={0.7}>
        {children}
      </TouchableOpacity>
    );
  }

  return <View style={cardStyle}>{children}</View>;
};

const styles = StyleSheet.create({
  card: {
    backgroundColor: '#fff',
    borderRadius: BorderRadius.lg,
    borderWidth: 1,
    borderColor: Colors.borderLight,
    elevation: 2,
    shadowColor: '#000',
    shadowOffset: {width: 0, height: 2},
    shadowOpacity: 0.05,
    shadowRadius: 3,
  },
  padding: {
    padding: Spacing.lg,
  },
  pressable: {
    activeOpacity: 0.7,
  },
});

export default Card;
